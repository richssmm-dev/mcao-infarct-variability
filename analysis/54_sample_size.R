# 54_sample_size.R
# Phase 5 (protocol item 13): sample size per group needed to detect a relative reduction in infarct volume.
#
# For a two-sample t test with equal variances, the standardised effect of a relative reduction r is d = r / CV,
# because the CV is SD/mean: a 30% reduction with CV 0.25 is d = 1.2. Power is computed exactly with the
# non-central t (no normal approximation), alpha two-sided 0.05, powers 80% and 90%, reductions 20-50%.
#
# Three CV inputs per stratum, which is the point of the table:
#   cv_pooled     the pooled estimate - what an "average" study faces
#   cv_pi_hi      the upper limit of the 95% prediction interval - a realistic worst case for a NEW study
# The prediction interval is wide (roughly 0.06-0.84 overall), so planning on the pooled CV alone underpowers a
# study that happens to be more variable than average; both columns are reported for that reason.
# Both SD/SEM scenarios are carried through (amendment 2026-12-22).
# Output: data/processed/analysis/sample_size_tables.csv

suppressPackageStartupMessages({library(dplyr); library(readr); library(tidyr)})

n_needed <- function(d, power, alpha = 0.05, nmax = 2000) {
  if (!is.finite(d) || d <= 0) return(NA_integer_)
  for (n in 2:nmax) {
    df <- 2 * (n - 1); ncp <- d * sqrt(n / 2)
    crit <- qt(1 - alpha / 2, df)
    pw <- pt(crit, df, ncp = ncp, lower.tail = FALSE) + pt(-crit, df, ncp = ncp)
    if (pw >= power) return(n)
  }
  NA_integer_
}

cv <- read_csv("data/processed/analysis/meta_cv_results.csv", show_col_types = FALSE) %>%
  filter(analysis == "primary (published numbers)") %>%
  select(scenario, stratum, groups, studies, cv_pooled = est, cv_pi_hi = pi_hi)

grid <- expand_grid(reduction = c(0.20, 0.30, 0.40, 0.50), power = c(0.80, 0.90))
tab <- cv %>% cross_join(grid) %>%
  mutate(n_pooled = mapply(function(r, c, p) n_needed(r / c, p), reduction, cv_pooled, power),
         n_worst  = mapply(function(r, c, p) n_needed(r / c, p), reduction, cv_pi_hi, power)) %>%
  mutate(across(c(cv_pooled, cv_pi_hi), ~ round(.x, 3)))
write_csv(tab, "data/processed/analysis/sample_size_tables.csv")

cat("== n per group, overall (all units), 80% power ==\n")
tab %>% filter(grepl("^ALL", stratum), power == 0.80) %>%
  select(scenario, reduction, cv_pooled, n_pooled, cv_pi_hi, n_worst) %>%
  as.data.frame() %>% print(row.names = FALSE)
cat("\n== n per group, mm3 stratum, 80% power ==\n")
tab %>% filter(stratum == "unit=mm3", power == 0.80) %>%
  select(scenario, reduction, cv_pooled, n_pooled, cv_pi_hi, n_worst) %>%
  as.data.frame() %>% print(row.names = FALSE)
cat(sprintf("\nrows: %d | strata: %d\n", nrow(tab), n_distinct(tab$stratum)))
