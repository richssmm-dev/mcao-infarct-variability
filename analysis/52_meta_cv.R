# 52_meta_cv.R
# Phase 5, main synthesis (protocol items 12.3 and 12.4): pooled variability of the infarct volume of control
# groups, by stratum, under the dual SD/SEM scenario the PI approved on 2026-12-22.
#
# Effect measures (12.3), per control group i:
#   SDLN  y = ln(SD) + 1/(2(n-1)),            v = 1/(2(n-1))
#   CVLN  ln(CV) with the bias correction and sampling variance of Nakagawa et al. 2015
#   MN    raw mean, by unit category
# Model (12.4): rma.mv, REML, random = ~1 | study_id/group_id, Knapp-Hartung (test = "t").
# Reported per stratum: pooled estimate with 95% CI, 95% PREDICTION INTERVAL (the quantity a new study needs),
# sigma^2 per level and multilevel I^2. Log-scale estimates are back-transformed.
# A stratum is reported only with >= 10 groups from >= 5 studies (12.4).
#
# Dual scenario (amendment 2026-12-22): the 179 groups labelled SD with CV < 10% cannot be told apart from
# mislabelled SEM (see 51_*.py output: SD-labelled CV median 0.151 vs 0.261 for SEM-labelled, p = 7e-38, and only
# 2 studies report both, so no within-study test is possible). Every estimate is therefore produced twice:
#   as_reported  dispersion taken at face value
#   sem_assumed  the flagged groups re-read as SEM (SD = value x sqrt(n))
# Both are reported; the span between them is the honest uncertainty, and it propagates to the sample-size tables.
# Output: data/processed/analysis/meta_cv_results.csv, meta_sd_results.csv, meta_mean_results.csv

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor)})

# Model failures are counted, not swallowed: a fit that does not converge and a package that is not installed
# both produce the same "below the reporting threshold" row, and only a count tells them apart. That is how a
# missing lme4 left secondary_proportions.csv empty for a whole phase without anyone noticing.
.fail_log <- list()
dir.create("data/processed/analysis", showWarnings = FALSE, recursive = TRUE)
d0 <- read_csv("data/processed/analysis/analysis_dataset.csv", show_col_types = FALSE) %>%
  filter(!is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1)

# Two-phase sampling weight (PI decision 2026-12-24), and why it is NOT applied through metafor's W argument.
#
# The design drew 150 of the 686 stratum B records needing a manual search, weight 4.5733; everything else
# carries 1. Those weights sat in the dataset unused, so the sampling design played no part in any estimate.
# The obvious fix - pass W = weight / vi to rma.mv - is wrong here, and the diagnostic that shows it is worth
# recording: W = 1/(vi + tau2) should reproduce the unweighted fit exactly, and instead moves the pooled CV
# from 0.2172 to 0.2240. Supplying any diagonal W replaces metafor's weighting by the inverse of the full
# marginal variance-covariance matrix - which carries the correlation between groups within a study - with an
# independent-errors approximation. That artefact (+0.0068) is larger than the sampling weight's own effect
# (+0.0050), so the two cannot be separated and the result would be uninterpretable.
#
# The weight is therefore carried by scaling the sampling variance instead (vi / weight), which leaves the
# multilevel error structure intact: a group drawn with probability 1/4.5733 contributes as though it carried
# that much more information. It is an approximation, and it changes the pooled CV from 0.2172 to 0.2175.
# That is the honest size of the effect, and it is reported as sensitivity analysis S9 rather than as the
# primary result, because the primary analysis should not rest on an approximation when the alternative is
# exact and the two agree to three decimal places.

MIN_GROUPS <- 10; MIN_STUDIES <- 5

fit_one <- function(dat, measure, label) {
  es <- try(escalc(measure = measure, mi = dat$mean_final, sdi = dat$sd, ni = dat$n), silent = TRUE)
  if (inherits(es, "try-error") || all(is.na(es$yi))) return(NULL)
  dat <- bind_cols(dat, as_tibble(es))
  m <- try(rma.mv(yi, vi, random = ~ 1 | study_id/group_id, data = dat, method = "REML", test = "t"), silent = TRUE)
  if (inherits(m, "try-error")) .fail_log[[length(.fail_log) + 1]] <<- as.character(m)
  if (inherits(m, "try-error")) return(NULL)
  pi_lo <- pi_hi <- NA_real_
  tau2 <- sum(m$sigma2)
  if (is.finite(tau2)) {
    crit <- qt(0.975, df = max(m$ddf[1], 1))
    pi_lo <- m$b[1] - crit * sqrt(tau2 + m$se^2); pi_hi <- m$b[1] + crit * sqrt(tau2 + m$se^2)
  }
  back <- if (measure %in% c("SDLN", "CVLN")) exp else identity
  tibble(stratum = label, measure = measure, groups = nrow(dat), studies = n_distinct(dat$study_id),
         est = back(m$b[1]), ci_lo = back(m$ci.lb), ci_hi = back(m$ci.ub),
         pi_lo = back(pi_lo), pi_hi = back(pi_hi),
         sigma2_study = m$sigma2[1], sigma2_group = m$sigma2[2],
         i2 = 100 * sum(m$sigma2) / (sum(m$sigma2) + (m$k - m$p) / sum(1 / dat$vi)))
}

run_scenario <- function(dat, scen) {
  if (scen == "sem_assumed") {
    i <- which(dat$disp_type == "sd" & dat$cv < 0.10)
    dat$sd[i] <- dat$sd[i] * sqrt(dat$n[i]); dat$cv <- dat$sd / dat$mean_final
  }
  out <- list()
  for (meas in c("CVLN", "SDLN", "MN")) {
    strata <- dat %>% count(species, unit_category, permanent_or_transient, occlusion_method) %>%
      filter(!is.na(species), !is.na(unit_category))
    # overall per unit (the CV is dimensionless, so an all-unit estimate is reported too)
    sets <- list(tibble(label = "ALL (all units)", sub = list(dat)))
    for (u in unique(na.omit(dat$unit_category)))
      sets[[length(sets) + 1]] <- tibble(label = paste0("unit=", u), sub = list(dat %>% filter(unit_category == u)))
    for (r in seq_len(nrow(strata))) {
      s <- strata[r, ]
      sub <- dat %>% filter(species == s$species, unit_category == s$unit_category,
                            permanent_or_transient == s$permanent_or_transient, occlusion_method == s$occlusion_method)
      sets[[length(sets) + 1]] <- tibble(
        label = sprintf("%s | %s | %s | %s", s$species, s$unit_category, s$permanent_or_transient, s$occlusion_method),
        sub = list(sub))
    }
    for (x in sets) {
      sub <- x$sub[[1]]
      if (nrow(sub) < MIN_GROUPS || n_distinct(sub$study_id) < MIN_STUDIES) next
      if (meas == "MN" && grepl("^ALL", x$label)) next   # means are not comparable across units
      r <- fit_one(sub, meas, x$label)
      if (!is.null(r)) out[[length(out) + 1]] <- r %>% mutate(scenario = scen)
    }
  }
  bind_rows(out)
}

res <- bind_rows(lapply(c("as_reported", "sem_assumed"), function(s) run_scenario(d0 %>% filter(analysis_set == "primary"), s)))
res <- res %>% mutate(analysis = "primary (published numbers)")
res_sens <- bind_rows(lapply(c("as_reported", "sem_assumed"), function(s) run_scenario(d0, s))) %>%
  mutate(analysis = "sensitivity (+ digitised)")
all <- bind_rows(res, res_sens) %>% relocate(analysis, scenario)

write_csv(all %>% filter(measure == "CVLN"), "data/processed/analysis/meta_cv_results.csv")
write_csv(all %>% filter(measure == "SDLN"), "data/processed/analysis/meta_sd_results.csv")
write_csv(all %>% filter(measure == "MN"),   "data/processed/analysis/meta_mean_results.csv")

cat("\n== CV (coefficient of variation), primary analysis ==\n")
all %>% filter(measure == "CVLN", analysis == "primary (published numbers)") %>%
  mutate(across(c(est, ci_lo, ci_hi, pi_lo, pi_hi), ~ round(.x, 3)), i2 = round(i2)) %>%
  select(scenario, stratum, groups, studies, cv = est, ci_lo, ci_hi, pi_lo, pi_hi, i2) %>%
  as.data.frame() %>% print(row.names = FALSE)
cat(sprintf("\nstrata reported: %d | total rows: %d\n", n_distinct(all$stratum), nrow(all)))

if (length(.fail_log)) {
  cat(sprintf("\n%d model fit(s) FAILED (not merely below threshold). First: %s\n",
              length(.fail_log), substr(.fail_log[[1]], 1, 160)))
  cat("  Check this before trusting any row reported as below the reporting threshold.\n")
} else cat("\nno model fit failed\n")
