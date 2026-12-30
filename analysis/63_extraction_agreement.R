# 63_extraction_agreement.R   (phase 5 deliverable, protocol item 10.4)
# Formal agreement between the two independent extractions, computed on the RANDOM 30% sample drawn on
# 2026-12-06 (seed 20261206) as the amendment requires - E2 readings made outside that draw are kept in the
# dataset but excluded here, because they are not a random sample and would flatter the estimate.
#   categorical fields -> Cohen's kappa (plus raw agreement, since kappa is undefined when one category dominates)
#   numeric fields     -> ICC(2,1), two-way random, single measure, absolute agreement, plus the median
#                         absolute relative error
# Protocol rule: any field below 0.80 is re-extracted in every article. The script prints which fields those are.
# Output: data/processed/analysis/extraction_agreement.csv
# Run: Rscript analysis/63_extraction_agreement.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(jsonlite); library(purrr); library(tidyr)})
RES <- "data/processed/extraction/results"; A <- "data/processed/analysis"

samp <- read_csv("data/processed/extraction/e2_sample.csv", show_col_types = FALSE) %>%
  filter(tolower(as.character(in_sample)) %in% c("true", "yes", "1"))
ids <- samp$screen_id[file.exists(file.path(RES, paste0("E1_", samp$screen_id, ".json"))) &
                      file.exists(file.path(RES, paste0("E2_", samp$screen_id, ".json")))]
cat(sprintf("random 30%% sample: %d articles drawn, %d with both E1 and E2 on disk\n", nrow(samp), length(ids)))

rdj <- function(p) tryCatch(fromJSON(p, simplifyVector = TRUE), error = function(e) NULL)
pull_one <- function(id, arm) {
  d <- rdj(file.path(RES, paste0(arm, "_", id, ".json"))); if (is.null(d)) return(NULL)
  st <- d$study; if (is.null(st)) st <- list()
  study <- tibble(screen_id = id, arm = arm, field = names(st),
                  value = vapply(st, function(x) if (length(x) == 0 || is.null(x)) NA_character_
                                 else as.character(x)[1], character(1)), group_label = NA_character_, idx = NA_integer_)
  study <- bind_rows(study, tibble(screen_id = id, arm = arm, field = "ft_decision",
                                   value = as.character(d$ft_decision %||% NA), group_label = NA_character_, idx = NA_integer_))
  g <- d$groups
  if (is.null(g) || length(g) == 0) return(study)
  if (is.data.frame(g)) gl <- split(g, seq_len(nrow(g))) else gl <- g
  grp <- imap_dfr(gl, function(row, i) {
    row <- as.list(row)
    lbl <- as.character(row$group_label %||% NA)
    tibble(screen_id = id, arm = arm, field = names(row), group_label = lbl, idx = as.integer(i),
           value = vapply(row, function(x) if (length(x) == 0 || is.null(x)) NA_character_
                          else as.character(x)[1], character(1)))
  })
  bind_rows(study, grp)
}
`%||%` <- function(a, b) if (is.null(a)) b else a
long <- map_dfr(ids, function(i) bind_rows(pull_one(i, "E1"), pull_one(i, "E2")))

norm <- function(x) {
  x <- tolower(trimws(as.character(x)))
  x <- gsub("[^a-z0-9]+", " ", x); x <- gsub("\\s+", " ", trimws(x))
  x <- gsub("\\b(group|grupo|gp|the)\\b", "", x); trimws(gsub("\\s+", " ", x))
}
ncount <- long %>% filter(!is.na(idx)) %>% distinct(screen_id, arm, idx) %>% count(screen_id, arm, name = "k") %>%
  pivot_wider(names_from = arm, values_from = k) %>% mutate(same_k = !is.na(E1) & !is.na(E2) & E1 == E2) %>%
  select(screen_id, same_k)
gl <- long %>% filter(!is.na(idx)) %>% left_join(ncount, by = "screen_id") %>%
  mutate(lab = norm(group_label))
# key 1: normalised label, when that label is unique inside the article for BOTH arms
uniq_lab <- gl %>% distinct(screen_id, arm, lab, idx) %>% count(screen_id, arm, lab) %>%
  group_by(screen_id, lab) %>% summarise(lab_ok = all(n == 1) & n() == 2, .groups = "drop")
gl <- gl %>% left_join(uniq_lab, by = c("screen_id", "lab")) %>%
  mutate(key = case_when(!is.na(lab_ok) & lab_ok & nzchar(lab) ~ paste0("L:", lab),
                         same_k ~ paste0("P:", idx), TRUE ~ NA_character_)) %>%
  filter(!is.na(key))
sl <- long %>% filter(is.na(idx)) %>% mutate(key = "study")
wide <- bind_rows(sl, gl) %>% filter(field != "group_label") %>%
  select(screen_id, key, field, arm, value) %>%
  pivot_wider(names_from = arm, values_from = value, values_fn = first) %>%
  filter(!(is.na(E1) & is.na(E2)))
cat(sprintf("paired units: %d study-level, %d group-level\n",
            n_distinct(paste(sl$screen_id, sl$key)), n_distinct(paste(gl$screen_id, gl$key))))

NUM <- c("year", "age_weeks", "weight_g", "filament_diameter", "occlusion_duration_min", "cbf_reduction_threshold",
         "anesthesia_duration", "assessment_timepoint_h", "slice_thickness_mm", "n_allocated", "n_analyzed",
         "infarct_mean", "dispersion_value", "median", "mortality_n", "excluded_n", "neuro_score_mean",
         "neuro_score_dispersion", "extractor_confidence_0_to_1")

kappa_of <- function(a, b) {
  keep <- !is.na(a) & !is.na(b); a <- tolower(trimws(a[keep])); b <- tolower(trimws(b[keep]))
  if (length(a) < 5) return(c(n = length(a), agree = NA, kappa = NA))
  po <- mean(a == b); lv <- union(a, b)
  pe <- sum(vapply(lv, function(k) mean(a == k) * mean(b == k), numeric(1)))
  c(n = length(a), agree = po, kappa = if (pe >= 1) NA_real_ else (po - pe) / (1 - pe))
}
icc_of <- function(a, b) {
  x <- suppressWarnings(as.numeric(a)); y <- suppressWarnings(as.numeric(b))
  keep <- is.finite(x) & is.finite(y); x <- x[keep]; y <- y[keep]
  if (length(x) < 5) return(c(n = length(x), icc = NA, mare = NA))
  n <- length(x); M <- cbind(x, y); gm <- mean(M)
  msr <- 2 * sum((rowMeans(M) - gm)^2) / (n - 1)
  msc <- n * sum((colMeans(M) - gm)^2) / 1
  mse <- (sum((M - gm)^2) - (n - 1) * msr - msc) / (n - 1)
  icc <- (msr - mse) / (msr + mse + 2 * (msc - mse) / n)
  rel <- abs(x - y) / pmax(abs((x + y) / 2), .Machine$double.eps)
  c(n = n, icc = max(min(icc, 1), -1), mare = median(rel[is.finite(rel)]))
}

res <- wide %>% group_by(field) %>% group_modify(function(df, key) {
  if (key$field %in% NUM) { v <- icc_of(df$E1, df$E2)
    tibble(type = "numeric", n = v[["n"]], statistic = "ICC(2,1)", value = v[["icc"]],
           median_abs_rel_error = v[["mare"]], raw_agreement = NA_real_)
  } else { v <- kappa_of(df$E1, df$E2)
    tibble(type = "categorical", n = v[["n"]], statistic = "Cohen's kappa", value = v[["kappa"]],
           median_abs_rel_error = NA_real_, raw_agreement = v[["agree"]]) }
}) %>% ungroup() %>% arrange(type, value)

write_csv(res, file.path(A, "extraction_agreement.csv"))
cat(sprintf("\n%d fields assessed; written to %s/extraction_agreement.csv\n", nrow(res), A))
cat("\n-- fields below the 0.80 threshold (protocol: re-extract in every article) --\n")
bad <- res %>% filter(!is.na(value), value < 0.80, n >= 20)
if (nrow(bad) == 0) cat("  none\n") else print(as.data.frame(bad %>% mutate(across(where(is.numeric), ~ round(.x, 3)))), row.names = FALSE)
cat("\n-- key fields --\n")
key <- res %>% filter(field %in% c("ft_decision", "infarct_mean", "dispersion_value", "dispersion_type", "n_analyzed",
                                   "species", "occlusion_duration_min", "unit_category", "infarct_method", "randomization"))
print(as.data.frame(key %>% mutate(across(where(is.numeric), ~ round(.x, 3)))), row.names = FALSE)
