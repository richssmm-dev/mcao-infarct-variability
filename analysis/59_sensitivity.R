# 59_sensitivity.R
# Phase 5 (protocol item 12.6): the eight pre-specified sensitivity analyses for the primary outcome (pooled CV).
#
#  1 excluding values digitised from figures
#  2 excluding converted dispersions (SEM, CI, median/IQR)
#  3 ambiguous SD/SEM groups under both scenarios (all SD / all SEM) - already the dual scenario of 52_*.R
#  4 restricted to studies that monitored cerebral blood flow by laser Doppler
#  5 excluding groups with unresolved plausibility flags
#  6 restricted to studies at low risk of bias in >= 5 SYRCLE domains
#  7 one control group per study (the largest n)
#  8 including preprints (its own dataset; see analysis/98_s8_preprints.R)
# Each is compared with the main estimate on the same model (rma.mv, REML, study/group, Knapp-Hartung).
# An analysis whose subset is too small to estimate is reported as such rather than with a fragile number:
# the threshold is the protocol's own, at least 10 groups from at least 5 studies.
# Output: data/processed/analysis/sensitivity_results.csv

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor)})
A <- "data/processed/analysis"
# Model failures are counted, not swallowed: a non-convergent fit and a missing package both return a
# "below threshold" row, and only a count tells them apart. This is how an absent lme4 hid for a phase.
.fail_log <- list()
d0 <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(!is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1)
rob <- read_csv(file.path(A, "rob_by_study.csv"), show_col_types = FALSE) %>%
  select(study_id, low_domains, low_risk_study, camarades_score)
d0 <- d0 %>% left_join(rob, by = "study_id")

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

fit <- function(dat, label, scen, weighted = FALSE) {
  if (weighted) {
    w <- suppressWarnings(as.numeric(dat$weight)); w[!is.finite(w) | w <= 0] <- 1
    dat$vi_raw <- dat$vi
  }
  if (nrow(dat) < 10 || n_distinct(dat$study_id) < 5)
    return(tibble(analysis = label, scenario = scen, groups = nrow(dat), studies = n_distinct(dat$study_id),
                  cv = NA_real_, ci_lo = NA_real_, ci_hi = NA_real_, pi_lo = NA_real_, pi_hi = NA_real_, i2 = NA_real_,
                  note = "below the reporting threshold (>=10 groups from >=5 studies)"))
  es <- escalc(measure = "CVLN", mi = dat$mean_final, sdi = dat$sd, ni = dat$n)
  dat <- bind_cols(dat, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))
  if (weighted) dat$vi <- dat$vi / w
  m <- try(rma.mv(yi, vi, random = ~ 1 | study_id/group_id, data = dat, method = "REML", test = "t"), silent = TRUE)
  if (inherits(m, "try-error")) .fail_log[[length(.fail_log) + 1]] <<- as.character(m)
  if (inherits(m, "try-error"))
    return(tibble(analysis = label, scenario = scen, groups = nrow(dat), studies = n_distinct(dat$study_id),
                  cv = NA_real_, ci_lo = NA_real_, ci_hi = NA_real_, pi_lo = NA_real_, pi_hi = NA_real_, i2 = NA_real_,
                  note = "model did not converge"))
  tau2 <- sum(m$sigma2); crit <- qt(0.975, df = max(m$ddf[1], 1))
  tibble(analysis = label, scenario = scen, groups = m$k, studies = n_distinct(dat$study_id),
         cv = exp(m$b[1]), ci_lo = exp(m$ci.lb), ci_hi = exp(m$ci.ub),
         pi_lo = exp(m$b[1] - crit * sqrt(tau2 + m$se^2)), pi_hi = exp(m$b[1] + crit * sqrt(tau2 + m$se^2)),
         i2 = 100 * tau2 / (tau2 + (m$k - m$p) / sum(1 / dat$vi)), note = "")
}

# S3 needs the groups the main analysis leaves out. Protocol item 10.3.1 gives a group whose error bar
# could not be identified as SD or SEM the label "unclear" and no SD, which keeps it out of the main
# estimate; item 12.6.3 then asks for a sensitivity analysis that puts those groups back, read once as SD
# and once as SEM. Until this was written S3 refit the primary set under the scenario switch instead,
# and since that switch only touches groups already labelled SD, the ambiguous groups entered no analysis
# at all. The two readings map onto the two scenarios: as_reported takes the label at face value and reads
# them as SD, sem_assumed reads them as SEM, which item 10.3.1 calls the conservative one.
amb <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(analysis_set == "primary", disp_type_std == "unclear",
         !is.na(disp_raw), disp_raw > 0, !is.na(n), n > 1, !is.na(mean_final), mean_final > 0) %>%
  left_join(rob, by = "study_id")

run <- function(scen) {
  d <- d0
  a <- amb %>% mutate(sd = if (scen == "sem_assumed") disp_raw * sqrt(n) else disp_raw,
                      cv = sd / mean_final, converted_flag = as.integer(scen == "sem_assumed"))
  if (scen == "sem_assumed") {
    i <- which(d$disp_type_std == "sd" & d$cv < 0.10)
    d$sd[i] <- d$sd[i] * sqrt(d$n[i]); d$cv <- d$sd / d$mean_final
  }
  p <- d %>% filter(analysis_set == "primary")
  bind_rows(
    fit(p, "main (primary set)", scen),
    fit(p, "S1 excluding digitised values", scen),                      # the primary set already excludes them
    fit(p %>% filter(converted_flag == 0), "S2 excluding converted dispersions", scen),
    fit(bind_rows(p, a), sprintf("S3 + ambiguous groups read as %s",
                                 if (scen == "sem_assumed") "SEM" else "SD"), scen),
    fit(p %>% filter(cbf_monitoring_laser_doppler_h == "yes"),   # harmonised: also catches "yes (preliminary/intermittent)" and laser speckle
        "S4 laser Doppler monitored", scen),
    fit(p %>% filter(flag_any == 0 | is.na(flag_any)), "S5 excluding plausibility flags", scen),
    fit(p %>% filter(low_risk_study == 1), "S6 low risk of bias (>=5 domains)", scen),
    fit(p %>% group_by(study_id) %>% slice_max(n, n = 1, with_ties = FALSE) %>% ungroup(),
        "S7 one group per study (largest n)", scen),
    # Not S8. The protocol's eighth sensitivity analysis is the preprint stratum, which has its own
    # dataset and lives in analysis/98_s8_preprints.R. This row is the complement of S1: the primary
    # set with the digitised groups put back. It was labelled S8 until 2026-12-29.
    fit(d, "S10 including the digitised sensitivity set", scen),
    fit(p, "S9 with the two-phase sampling weight", scen, weighted = TRUE)
  )
}

res <- bind_rows(lapply(c("as_reported", "sem_assumed"), run))
write_csv(res, file.path(A, "sensitivity_results.csv"))
res %>% mutate(across(c(cv, ci_lo, ci_hi, pi_lo, pi_hi), ~ round(.x, 3)), i2 = round(i2)) %>%
  select(scenario, analysis, groups, studies, cv, ci_lo, ci_hi, i2, note) %>%
  as.data.frame() %>% print(row.names = FALSE)

if (length(.fail_log)) {
  cat(sprintf("\n%d model fit(s) FAILED (not merely below threshold). First: %s\n",
              length(.fail_log), substr(.fail_log[[1]], 1, 160)))
  cat("  Check this before trusting any row reported as below the reporting threshold.\n")
} else cat("\nno model fit failed\n")
