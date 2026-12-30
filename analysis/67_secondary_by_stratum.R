# 67_secondary_by_stratum.R   (phase 6, protocol item 12.7)
# Mortality and exclusion of animals in control groups, pooled by stratum. 55_secondary_outcomes.R produced the
# overall proportions; the protocol asks for them stratified, which is where they are actually useful - someone
# planning a 90-minute filament occlusion in rats needs that stratum's attrition, not the grand mean.
#
# These proportions are estimated only among studies that REPORT the quantity, which is a minority, so each row
# carries the share of groups in its stratum that reported at all. Where most studies are silent, the pooled
# proportion describes the reporting ones and not the stratum, and that is stated rather than implied: a
# stratum whose reporting rate is low gets its estimate marked as such in the output.
#
# Output: data/processed/analysis/secondary_by_stratum.csv
# Run: Rscript analysis/67_secondary_by_stratum.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor); library(tidyr)})
A <- "data/processed/analysis"
d <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(analysis_set == "primary", !is.na(n), n > 1) %>%
  mutate(alloc = suppressWarnings(as.numeric(n_allocated)),
         mort  = suppressWarnings(as.numeric(mortality_n)),
         excl  = suppressWarnings(as.numeric(excluded_n)),
         denom = ifelse(!is.na(alloc) & alloc >= n, alloc, n),
         duration_band = case_when(is.na(occlusion_duration_min) ~ "not reported",
                                   occlusion_duration_min <= 45 ~ "<=45 min",
                                   occlusion_duration_min <= 60 ~ "60 min",
                                   occlusion_duration_min <= 90 ~ "90 min", TRUE ~ ">90 min"))

pool <- function(dat, ev, label, stratum) {
  dd <- dat %>% filter(!is.na(.data[[ev]]), !is.na(denom), denom > 0, .data[[ev]] <= denom)
  reported <- nrow(dd); total <- nrow(dat)
  if (reported < 10 || n_distinct(dd$study_id) < 5)
    return(tibble(outcome = label, stratum = stratum, groups_reporting = reported, groups_total = total,
                  pct_reporting = 100 * reported / max(total, 1), pooled_pct = NA_real_,
                  ci_lo = NA_real_, ci_hi = NA_real_, animals = sum(dd$denom),
                  note = "below the reporting threshold (10 groups / 5 studies)"))
  # Logit-transformed proportions with a 0.5 continuity correction for zero counts, then the same multilevel
  # random-effects model used throughout (study / group). rma.glmm would need lme4, which is not in this
  # environment - and when it is absent it fails inside try() and writes nothing, which is how the overall
  # proportions in 55_secondary_outcomes.R came to be silently missing.
  esp <- escalc(measure = "PLO", xi = dd[[ev]], ni = dd$denom, add = 0.5, to = "only0")
  dd <- bind_cols(dd, as_tibble(esp)) %>% filter(!is.na(yi), !is.na(vi), is.finite(vi))
  if (nrow(dd) < 10) return(tibble(outcome = label, stratum = stratum, groups_reporting = reported,
         groups_total = total, pct_reporting = 100 * reported / max(total, 1), pooled_pct = NA_real_,
         ci_lo = NA_real_, ci_hi = NA_real_, animals = sum(dd$denom), note = "no usable variance"))
  m <- try(rma.mv(yi, vi, random = ~ 1 | study_id/group_id, data = dd, test = "t"), silent = TRUE)
  if (inherits(m, "try-error") || is.null(m$b))
    return(tibble(outcome = label, stratum = stratum, groups_reporting = reported, groups_total = total,
                  pct_reporting = 100 * reported / max(total, 1), pooled_pct = NA_real_,
                  ci_lo = NA_real_, ci_hi = NA_real_, animals = sum(dd$denom), note = "model did not converge"))
  tr <- function(x) 100 * plogis(x)
  tibble(outcome = label, stratum = stratum, groups_reporting = reported, groups_total = total,
         pct_reporting = 100 * reported / max(total, 1), pooled_pct = tr(m$b[1]),
         ci_lo = tr(m$ci.lb), ci_hi = tr(m$ci.ub), animals = sum(dd$denom),
         note = if (100 * reported / max(total, 1) < 50)
                  "fewer than half the groups in this stratum report this" else NA_character_)
}

strata <- list(`ALL` = d)
for (v in c("species", "unit_category", "duration_band", "occlusion_method"))
  for (lv in sort(unique(na.omit(d[[v]]))))
    strata[[paste0(v, "=", lv)]] <- d %>% filter(.data[[v]] == lv)

res <- bind_rows(lapply(names(strata), function(s) bind_rows(
  pool(strata[[s]], "mort", "mortality", s),
  pool(strata[[s]], "excl", "exclusions", s))))
write_csv(res, file.path(A, "secondary_by_stratum.csv"))

cat("== mortality and exclusions, by stratum (control groups, primary set) ==\n")
res %>% filter(!is.na(pooled_pct)) %>%
  mutate(across(c(pooled_pct, ci_lo, ci_hi, pct_reporting), ~ round(.x, 1))) %>%
  arrange(outcome, desc(groups_reporting)) %>%
  select(outcome, stratum, reporting = groups_reporting, of = groups_total,
         pct_rep = pct_reporting, pooled_pct, ci_lo, ci_hi, note) %>%
  as.data.frame() %>% print(row.names = FALSE)
cat(sprintf("\n%d of %d stratum-outcome combinations are below the reporting threshold\n",
            sum(is.na(res$pooled_pct)), nrow(res)))
cat(sprintf("written: %s/secondary_by_stratum.csv\n", A))
