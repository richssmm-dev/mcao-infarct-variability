# 73_harmonise_rigour.R   (phase 6, found by 72_sweep_silent_failures.py)
# The study-level rigour items were also captured as free text, and 55/62 counted them with
# `tolower(x) %in% c("yes", "y", "sim")`, which matches a bare "yes" and nothing else. Twenty-one studies that
# describe randomisation as "yes (randomly divided into three groups)" and twenty-two that describe blinding as
# "yes (...)" were therefore counted as NOT reporting it. The effect on the headline percentages is about two
# points, so no conclusion changes - but the same filter also hid something that does matter.
#
# Blinding of the OUTCOME is not one thing. Nine of those variants say in so many words that the neurological
# score was assessed blind and the infarct measurement was not: "yes (neurological scoring blinded; infarct not
# stated)". The primary outcome of this review is infarct volume. Counting those studies as blinded would
# overstate the rigour of exactly the measurement the review depends on, so blinding is split in two:
#   blinded_outcome_any      - any outcome assessed blind (the SYRCLE domain as usually scored)
#   blinded_infarct          - the infarct measurement specifically, "unclear" where a study blinds another
#                              outcome and says nothing about the infarct
# Attrition reporting is NOT affected: study_mortality_reported and study_exclusions_reported carry only
# no / yes / zero_stated, so the attrition result (CV ratio 0.784) stands as computed.
#
# Output: data/processed/extraction/final_articles_rigour.csv
# Run: Rscript analysis/73_harmonise_rigour.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(stringr); library(tidyr)})
E <- "data/processed/extraction"
art <- read_csv(file.path(E, "final_articles.csv"), show_col_types = FALSE)

yn <- function(x) {
  v <- tolower(trimws(ifelse(is.na(x), "", as.character(x))))
  case_when(str_starts(v, "yes") | v %in% c("y", "sim", "reported", "true") ~ "yes",
            # Approval and compliance are often stated without the word "yes": "institutional animal ethics
            # committee approved", "GSK IACUC approved", "institutional guidelines".
            str_detect(v, "approv|iacuc|ethic|institutional guideline|directive|licen[cs]e|permit") ~ "yes",
            str_starts(v, "no") | v %in% c("n", "nao", "não", "false") ~ "no",
            v %in% c("", "na", "not_reported", "nr", "unclear", "not stated", "unspecified") ~ "not_reported",
            TRUE ~ "not_reported")
}
# Two fields do NOT take a yes/no mapping and are handled separately below. Forcing them through yn() is how
# conflict of interest came out as 0.0% reported, which would have reached the manuscript as "no study stated
# a conflict of interest position" when 58% of them do.
items <- c("study_randomization", "study_allocation_concealment", "study_blinded_surgery",
           "study_blinded_outcome", "study_sample_size_calculation_reported",
           "study_exclusion_criteria_prespecified", "study_arrive_compliance_statement",
           "study_animal_welfare_approval")
items <- intersect(items, names(art))

out <- art %>% select(study_id = screen_id, ft_decision, year = study_year, all_of(items))
for (v in items) out[[paste0(v, "_h")]] <- yn(art[[v]])

# The infarct-specific reading of outcome blinding.
bo <- tolower(trimws(ifelse(is.na(art$study_blinded_outcome), "", as.character(art$study_blinded_outcome))))
out <- out %>% mutate(
  blinded_outcome_any = study_blinded_outcome_h,
  blinded_infarct = case_when(
    str_detect(bo, "infarct (volume )?(not stated|measurement not stated|not)") ~ "unclear",
    str_detect(bo, "neurolog|behavio|tunel|neuron count") & !str_detect(bo, "infarct") ~ "unclear",
    str_detect(bo, "infarct") & str_starts(bo, "yes") ~ "yes",
    study_blinded_outcome_h == "yes" ~ "yes",
    study_blinded_outcome_h == "no" ~ "no",
    TRUE ~ "not_reported"))
# Conflict of interest is a three-state field in its own vocabulary (none_declared / declared / not_reported),
# not a yes/no one. What matters for reporting quality is whether the study took a position at all.
coi <- tolower(trimws(ifelse(is.na(art$study_conflict_of_interest_stated), "",
                             as.character(art$study_conflict_of_interest_stated))))
out <- out %>% mutate(
  conflict_of_interest = case_when(str_detect(coi, "none_declared|none declared|no conflict|no competing") ~ "none_declared",
                                   str_detect(coi, "^declared|conflict declared|competing") ~ "declared",
                                   TRUE ~ "not_reported"),
  conflict_position_stated = ifelse(conflict_of_interest == "not_reported", "no", "yes"))
write_csv(out, file.path(E, "final_articles_rigour.csv"))

inc <- out %>% filter(ft_decision == "include")
cat(sprintf("included studies: %d\n\n", nrow(inc)))
cat("reporting of each rigour item, counted the old way (bare \"yes\" only) and harmonised:\n")
cmp <- bind_rows(lapply(items, function(v) {
  old <- mean(tolower(trimws(inc[[v]])) %in% c("yes", "y", "sim"), na.rm = TRUE)
  new <- mean(inc[[paste0(v, "_h")]] == "yes", na.rm = TRUE)
  tibble(item = sub("^study_", "", v), old_pct = 100 * old, harmonised_pct = 100 * new,
         missed = round(100 * (new - old), 2))
}))
cmp %>% mutate(across(where(is.numeric), ~ round(.x, 1))) %>% arrange(desc(missed)) %>%
  as.data.frame() %>% print(row.names = FALSE)

cat("\nblinding of the outcome, read two ways:\n")
inc %>% count(blinded_outcome_any, blinded_infarct) %>%
  mutate(pct = round(100 * n / nrow(inc), 1)) %>% as.data.frame() %>% print(row.names = FALSE)
cat(sprintf("\nany outcome blinded: %.1f%% | infarct measurement specifically: %.1f%%\n",
            100 * mean(inc$blinded_outcome_any == "yes"), 100 * mean(inc$blinded_infarct == "yes")))
cat("\nconflict of interest, a three-state field that the yes/no filter read as 0.0%:\n")
inc %>% count(conflict_of_interest) %>% mutate(pct = round(100 * n / nrow(inc), 1)) %>%
  as.data.frame() %>% print(row.names = FALSE)
cat(sprintf("took a position at all: %.1f%% of included studies\n",
            100 * mean(inc$conflict_position_stated == "yes")))
cat(sprintf("written: %s/final_articles_rigour.csv\n", E))
