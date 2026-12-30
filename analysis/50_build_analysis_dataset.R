# 50_build_analysis_dataset.R
# Phase 5, step 1: the analysis dataset (protocol items 12.1 and 12.2).
#
# Input : data/processed/extraction/final_groups.csv   (one row per control group, after reconciliation)
#         data/processed/extraction/digitized_final.csv (value of the groups whose number is only in a figure)
#         data/processed/extraction/final_articles.csv  (eligibility and study-level fields)
# Output: data/processed/analysis/analysis_dataset.csv  one row per eligible primary control group
#         data/processed/analysis/plausibility_flags.csv  groups to be reviewed by the PI (nothing is dropped)
#
# Standardisation (12.1): SEM -> SD with the analysed n; 95% CI -> SD with the t distribution; median and IQR or
# range -> mean and SD by Luo et al. 2018 / Wan et al. 2014 (estmeansd). Every conversion sets converted_flag = 1.
# Units are never mixed: unit_category stays as a stratum. The CV, being dimensionless, allows a joint secondary
# analysis with the unit as a moderator.
# Plausibility (12.2) only flags; no row is removed here.

suppressPackageStartupMessages({library(dplyr); library(readr); library(tidyr); library(estmeansd)})
dir.create("data/processed/analysis", showWarnings = FALSE, recursive = TRUE)
B <- "data/processed/extraction"

g   <- read_csv(file.path(B, "final_groups.csv"),   show_col_types = FALSE, guess_max = 10000)
dig <- read_csv(file.path(B, "digitized_final.csv"), show_col_types = FALSE, guess_max = 10000)
art <- read_csv(file.path(B, "final_articles.csv"),  show_col_types = FALSE, guess_max = 10000)

# Duplicate publications removed by PI decision, read from a file rather than hard-coded so the reason and
# the date travel with the data and the count reaches the PRISMA diagram (74_duplicate_review.py produced the
# candidates; duplicate_decisions.csv records what was decided and why each survivor was the one kept).
dups <- if (file.exists(file.path(B, "duplicate_decisions.csv")))
  read_csv(file.path(B, "duplicate_decisions.csv"), show_col_types = FALSE) else tibble(removed_study_id = character())
if (nrow(dups)) cat(sprintf("duplicate publications removed by PI decision: %d (%s)\n",
                            nrow(dups), paste(dups$removed_study_id, collapse = ", ")))

inc <- art %>% filter(ft_decision == "include", !screen_id %in% dups$removed_study_id) %>%
  select(study_id = screen_id, set, stratum, weight, study_year = study_year, study_journal = study_journal)
num <- function(x) suppressWarnings(as.numeric(gsub(",", ".", as.character(x))))

d <- g %>%
  filter(measure_role == "primary" | is.na(measure_role)) %>%
  inner_join(inc %>% select(study_id, weight), by = "study_id") %>%
  left_join(dig %>% select(group_id, dig_mean = digitised_mean, dig_disp = digitised_dispersion,
                           dig_type = dispersion_type, dig_src = value_source, dig_small = small_error_bar),
            by = "group_id") %>%
  mutate(
    across(c(infarct_mean, dispersion_value, median, n_analyzed, n_allocated, occlusion_duration_min,
             assessment_timepoint_h, mortality_n, excluded_n), num),
    # the published number always wins; the digitised value is used only when the article shows it in a figure only
    from_figure = (value_source == "figure") | (!is.na(dig_src) & grepl("^published", dig_src) == FALSE & is.na(infarct_mean)),
    mean_raw = ifelse(!is.na(infarct_mean), infarct_mean, dig_mean),
    disp_raw = ifelse(!is.na(infarct_mean), dispersion_value, dig_disp),
    disp_type = tolower(ifelse(!is.na(infarct_mean) & !is.na(dispersion_type) & dispersion_type != "",
                               dispersion_type, coalesce(dig_type, dispersion_type))),
    digitized_flag = as.integer(is.na(infarct_mean) & !is.na(dig_mean)),
    n = n_analyzed
  )

# ---- the dispersion label, read ---------------------------------------------
# disp_type keeps whatever the extractor or the digitiser wrote, because that is the provenance. The
# conversion below needs a word it can act on, and the two are not the same thing: the digitisation
# qualified almost every label - "sem (assumed from legend)", "sd (per caption)", "sem (cap centre minus
# bar top)". Matching the raw string exactly dropped 99 groups that had a mean, a dispersion and an n and
# said plainly which of the two the dispersion was. disp_type_std is that word and nothing else.
#
# A label that does not open with sd, sem, se or ci is left NA on purpose. "error bar (upper cap)" and
# "not stated (sd/sem unknown)" do not say which it is, and guessing would be the silent inference the
# protocol's item 10.3.1 forbids; those groups belong in the ambiguous set, not in a conversion.
std_type <- function(x) {
  x <- trimws(tolower(ifelse(is.na(x), "", x)))
  out <- rep(NA_character_, length(x))
  out[grepl("^sem\\b", x) | grepl("^se\\b", x)] <- "sem"
  out[grepl("^sd\\b", x)]                         <- "sd"
  out[grepl("^ci\\b", x) | grepl("^95% ci", x)]   <- "ci"
  out[grepl("^iqr\\b", x)]                        <- "iqr"
  out[grepl("^range\\b", x)]                      <- "range"
  out[x == "unclear" | grepl("^unclear\\b", x)]    <- "unclear"
  out
}
d$disp_type_std <- std_type(d$disp_type)
cat(sprintf("dispersion labels: %d of %d rows resolve to sd, sem or ci (%d did under exact matching)\n",
            sum(d$disp_type_std %in% c("sd", "sem", "ci")), nrow(d),
            sum(d$disp_type %in% c("sd", "sem", "ci"))))

# ---- dispersion -> SD ------------------------------------------------------
to_sd <- function(type, value, n, iqr, rng, med, mean) {
  sd <- rep(NA_real_, length(value)); conv <- rep(0L, length(value))
  for (i in seq_along(value)) {
    ty <- type[i]; v <- value[i]; ni <- n[i]
    if (!is.na(v) && !is.na(ty)) {
      if (ty == "sd") { sd[i] <- v }
      else if (ty == "sem" && !is.na(ni) && ni > 1) { sd[i] <- v * sqrt(ni); conv[i] <- 1L }
      else if (ty == "ci" && !is.na(ni) && ni > 1) { sd[i] <- sqrt(ni) * (2 * v) / (2 * qt(0.975, ni - 1)); conv[i] <- 1L }
    }
    if (is.na(sd[i]) && !is.na(iqr[i]) && !is.na(med[i]) && !is.na(ni) && ni > 1) {
      q <- suppressWarnings(as.numeric(strsplit(gsub("[^0-9.;,-]", "", iqr[i]), "[;,]")[[1]]))
      if (length(q) == 2 && all(is.finite(q))) {
        est <- try(estmeansd::qe.mean.sd(q1.val = min(q), med.val = med[i], q3.val = max(q), n = ni), silent = TRUE)
        if (!inherits(est, "try-error")) { sd[i] <- est$sd; conv[i] <- 1L }
      }
    }
  }
  list(sd = sd, converted = conv)
}
conv <- to_sd(d$disp_type_std, d$disp_raw, d$n, d$iqr, d$range, d$median, d$mean_raw)
d$sd <- conv$sd; d$converted_flag <- conv$converted
d$mean_final <- ifelse(is.na(d$mean_raw) & !is.na(d$median), d$median, d$mean_raw)
d$cv <- d$sd / d$mean_final

# ---- plausibility flags (12.2): flag only, never drop ----------------------
d <- d %>% mutate(
  flag_pct_over_100 = as.integer(unit_category %in% c("pct_hemisphere_ipsi", "pct_hemisphere_contra", "pct_brain",
                                                      "pct_unspecified") & mean_final > 100),
  flag_cv_low  = as.integer(!is.na(cv) & cv < 0.10),   # SEM probably labelled as SD
  flag_cv_high = as.integer(!is.na(cv) & cv > 1.00),
  flag_volume  = as.integer(unit_category == "mm3" & ((species == "rat" & mean_final > 600) |
                                                      (species == "mouse" & mean_final > 150))),
  flag_n       = as.integer(!is.na(n_allocated) & !is.na(n) & n > n_allocated),
  flag_mortality = as.integer(!is.na(mortality_n) & !is.na(n_allocated) & mortality_n > n_allocated),
  flag_any = pmax(flag_pct_over_100, flag_cv_low, flag_cv_high, flag_volume, flag_n, flag_mortality, na.rm = TRUE),
  analysis_set = ifelse(digitized_flag == 1, "sensitivity_only", "primary")   # amendment 2026-12-17
)

write_csv(d, "data/processed/analysis/analysis_dataset.csv", na = "")
write_csv(d %>% filter(flag_any == 1) %>%
            select(study_id, group_id, species, unit_category, n, mean_final, sd, cv, disp_type,
                   starts_with("flag_"), ambiguity_note),
          "data/processed/analysis/plausibility_flags.csv", na = "")

usable <- d %>% filter(!is.na(mean_final), !is.na(sd), !is.na(n), n > 1, mean_final > 0)
cat(sprintf("groups: %d | usable (mean, SD, n): %d | primary set: %d | sensitivity only: %d\n",
            nrow(d), nrow(usable), sum(usable$analysis_set == "primary"), sum(usable$analysis_set == "sensitivity_only")))
cat(sprintf("converted dispersions: %d | flagged for PI review: %d\n", sum(d$converted_flag, na.rm = TRUE), sum(d$flag_any, na.rm = TRUE)))
print(usable %>% count(analysis_set, unit_category) %>% arrange(desc(n)), n = 20)
