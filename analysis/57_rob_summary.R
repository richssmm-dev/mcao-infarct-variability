# 57_rob_summary.R
# Phase 5 (protocol item 11): consolidates the per-study SYRCLE and CAMARADES judgements written by the
# assessment pass into tables, and joins them to the analysis dataset so that the CAMARADES score can act as a
# continuous moderator (12.5) and sensitivity 6 (low risk in >= 5 SYRCLE domains) becomes possible.
# Input : data/processed/extraction/rob/RB_<screen_id>.json
# Output: data/processed/analysis/rob_by_study.csv      one row per study, domains as columns
#         data/processed/analysis/rob_summary.csv       proportion low/high/unclear per domain
#         data/processed/analysis/rob_by_year.csv       proportion judged low risk per domain and year

suppressPackageStartupMessages({library(dplyr); library(readr); library(purrr); library(tidyr); library(jsonlite)})
A <- "data/processed/analysis"; dir.create(A, showWarnings = FALSE, recursive = TRUE)
fs <- list.files("data/processed/extraction/rob", pattern = "^RB_.*\\.json$", full.names = TRUE)
stopifnot(length(fs) > 0)

rows <- map(fs, function(p) {
  j <- tryCatch(fromJSON(p, simplifyVector = FALSE), error = function(e) NULL)
  if (is.null(j) || is.null(j$screen_id)) return(NULL)
  syr <- j$syrcle %||% list()
  cam <- j$camarades %||% list()
  tibble(study_id = j$screen_id,
         !!!set_names(map_chr(syr, ~ as.character(.x$judgement %||% NA)), paste0("syrcle_", names(syr))),
         camarades_score = suppressWarnings(as.numeric(j$camarades_score %||% sum(unlist(cam), na.rm = TRUE))),
         notes = as.character(j$notes %||% ""))
}) %>% compact() %>% bind_rows()

dom <- grep("^syrcle_", names(rows), value = TRUE)
rows <- rows %>% mutate(low_domains = rowSums(across(all_of(dom), ~ .x == "low"), na.rm = TRUE),
                        high_domains = rowSums(across(all_of(dom), ~ .x == "high"), na.rm = TRUE),
                        low_risk_study = as.integer(low_domains >= 5))   # sensitivity 6 (12.6)
# Risk of bias is assessed on a file per study, and that folder also holds assessments for studies that did
# not end up in the synthesis: R00855 was retracted and excluded, and R00106 was later judged a duplicate
# publication. Leaving them in put the figure's denominator at 1,060 against an included set of 1,058.
E <- "data/processed/extraction"
inc <- read_csv(file.path(E, "final_articles.csv"), show_col_types = FALSE) %>%
  filter(ft_decision == "include") %>% pull(screen_id)
dups <- if (file.exists(file.path(E, "duplicate_decisions.csv")))
  read_csv(file.path(E, "duplicate_decisions.csv"), show_col_types = FALSE)$removed_study_id else character()
dropped <- setdiff(rows$study_id, setdiff(inc, dups))
if (length(dropped))
  cat(sprintf("assessed but not in the synthesis, so dropped here: %d (%s)\n",
              length(dropped), paste(head(dropped, 6), collapse = ", ")))
rows <- rows %>% filter(study_id %in% inc, !study_id %in% dups)
cat(sprintf("risk of bias summarised over %d studies\n", nrow(rows)))
write_csv(rows, file.path(A, "rob_by_study.csv"))

summ <- rows %>% select(all_of(dom)) %>% pivot_longer(everything(), names_to = "domain", values_to = "judgement") %>%
  filter(!is.na(judgement)) %>% count(domain, judgement) %>% group_by(domain) %>%
  mutate(pct = round(100 * n / sum(n), 1)) %>% ungroup() %>%
  pivot_wider(id_cols = domain, names_from = judgement, values_from = pct, values_fill = 0) %>%
  mutate(domain = sub("^syrcle_", "", domain))
write_csv(summ, file.path(A, "rob_summary.csv"))

art <- read_csv("data/processed/extraction/final_articles.csv", show_col_types = FALSE) %>%
  select(study_id = screen_id, year = study_year)
by_year <- rows %>% left_join(art, by = "study_id") %>% filter(!is.na(year)) %>%
  pivot_longer(all_of(dom), names_to = "domain", values_to = "judgement") %>%
  group_by(domain, year) %>% summarise(pct_low = 100 * mean(judgement == "low", na.rm = TRUE), n = n(), .groups = "drop")
write_csv(by_year, file.path(A, "rob_by_year.csv"))

cat(sprintf("studies assessed: %d | median CAMARADES %.0f | median low-risk domains %.0f | low risk (>=5 domains): %d (%.0f%%)\n",
            nrow(rows), median(rows$camarades_score, na.rm = TRUE), median(rows$low_domains),
            sum(rows$low_risk_study), 100 * mean(rows$low_risk_study)))
cat("\nSYRCLE, % of studies per judgement:\n")
summ %>% as.data.frame() %>% print(row.names = FALSE)
