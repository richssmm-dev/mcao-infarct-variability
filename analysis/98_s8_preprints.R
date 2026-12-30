# 98_s8_preprints.R
# Sensitivity analysis 8 (protocol item 12.6): the primary synthesis with the preprint stratum added.
#
# The preprint rows come from analysis/97_build_s8_input.py, which carries the adjudicated value for each
# group and the dispersion in the type the paper reports it in. The conversion to an SD happens here, with
# the same function the main dataset uses, so no part of the comparison can turn on the conversion. That
# function is copied rather than sourced, because 50_build_analysis_dataset.R is a script and not a library;
# the copy is checked against the main dataset's own sd column before anything is fitted, and the script
# stops if they disagree.
#
# Three fits per scenario: the primary set on its own (the reference), the preprints on their own, and the
# two together (S8). The model is the protocol's: rma.mv, REML, study/group random effects, Knapp-Hartung.
#
# Output: data/processed/analysis/s8_preprints.csv

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor)})
A <- "data/processed/analysis"
P <- "data/processed/sr_preprints"

# ---- the conversion, copied verbatim from 50_build_analysis_dataset.R ------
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

main <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE)

# the copy has to reproduce the main dataset exactly, or the comparison is not like for like
# disp_type_std, not disp_type: since 2026-12-29 the main pipeline reads the label's prefix into a
# standard word and converts from that, leaving disp_type holding the extractor's own wording.
chk <- to_sd(main$disp_type_std, main$disp_raw, main$n, main$iqr, main$range, main$median, main$mean_raw)$sd
bad <- sum(!( (is.na(chk) & is.na(main$sd)) | (!is.na(chk) & !is.na(main$sd) & abs(chk - main$sd) < 1e-9) ))
if (bad > 0) stop(sprintf("to_sd no longer reproduces the main dataset on %d rows; the copy has drifted", bad))
cat(sprintf("to_sd reproduces the main dataset on all %d rows\n", nrow(main)))

d0 <- main %>% filter(!is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1)

pp <- read_csv(file.path(P, "s8_input.csv"), show_col_types = FALSE) %>%
  mutate(mean_raw = infarct_mean, disp_raw = dispersion_value, disp_type = dispersion_type,
         n = n_analyzed, median = NA_real_, iqr = NA_character_, range = NA_character_)
cv_pp <- to_sd(pp$disp_type, pp$disp_raw, pp$n, pp$iqr, pp$range, pp$median, pp$mean_raw)
pp$sd <- cv_pp$sd; pp$converted_flag <- cv_pp$converted
pp <- pp %>% mutate(mean_final = mean_raw, cv = sd / mean_final, analysis_set = "preprint") %>%
  filter(!is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1)
cat(sprintf("preprints: %d rows in, %d usable after the conversion (%d dropped for an unresolved type)\n",
            nrow(cv_pp$sd %>% as.data.frame()), nrow(pp), length(cv_pp$sd) - nrow(pp)))

keep <- c("study_id", "group_id", "species", "unit_category", "n", "mean_final", "sd", "cv",
          "disp_type", "converted_flag", "weight", "analysis_set")
prim <- d0 %>% filter(analysis_set == "primary") %>% select(all_of(keep))
pre  <- pp %>% select(all_of(keep))

fit <- function(dat, label, scen) {
  if (nrow(dat) < 10 || n_distinct(dat$study_id) < 5)
    return(tibble(analysis = label, scenario = scen, groups = nrow(dat), studies = n_distinct(dat$study_id),
                  cv = NA_real_, ci_lo = NA_real_, ci_hi = NA_real_, pi_lo = NA_real_, pi_hi = NA_real_,
                  i2 = NA_real_, note = "below the reporting threshold"))
  es <- escalc(measure = "CVLN", mi = dat$mean_final, sdi = dat$sd, ni = dat$n)
  dat <- bind_cols(dat, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))
  m <- try(rma.mv(yi, vi, random = ~ 1 | study_id/group_id, data = dat, method = "REML", test = "t"), silent = TRUE)
  if (inherits(m, "try-error"))
    return(tibble(analysis = label, scenario = scen, groups = nrow(dat), studies = n_distinct(dat$study_id),
                  cv = NA_real_, ci_lo = NA_real_, ci_hi = NA_real_, pi_lo = NA_real_, pi_hi = NA_real_,
                  i2 = NA_real_, note = "model did not converge"))
  tau2 <- sum(m$sigma2); crit <- qt(0.975, df = m$k - m$p)
  tibble(analysis = label, scenario = scen, groups = nrow(dat), studies = n_distinct(dat$study_id),
         cv = exp(m$b[1]), ci_lo = exp(m$ci.lb), ci_hi = exp(m$ci.ub),
         pi_lo = exp(m$b[1] - crit * sqrt(tau2 + m$se^2)), pi_hi = exp(m$b[1] + crit * sqrt(tau2 + m$se^2)),
         i2 = 100 * tau2 / (tau2 + (m$k - m$p) / sum(1 / dat$vi)), note = "")
}

run <- function(scen) {
  a <- prim; b <- pre
  if (scen == "sem_assumed") {
    # the same rule the main sensitivity script applies: an SD label on a group whose CV is under 0.10 is
    # read as a standard error instead
    i <- which(a$disp_type == "sd" & a$cv < 0.10); a$sd[i] <- a$sd[i] * sqrt(a$n[i]); a$cv <- a$sd / a$mean_final
    j <- which(b$disp_type == "sd" & b$cv < 0.10); b$sd[j] <- b$sd[j] * sqrt(b$n[j]); b$cv <- b$sd / b$mean_final
  }
  bind_rows(
    fit(a, "primary set (reference)", scen),
    fit(b, "preprints only", scen),
    fit(bind_rows(a, b), "S8 primary set plus preprints", scen)
  )
}

res <- bind_rows(lapply(c("as_reported", "sem_assumed"), run))
write_csv(res, file.path(A, "s8_preprints.csv"))
res %>% mutate(across(c(cv, ci_lo, ci_hi, pi_lo, pi_hi), ~ round(.x, 4)), i2 = round(i2)) %>%
  select(scenario, analysis, groups, studies, cv, ci_lo, ci_hi, pi_lo, pi_hi, i2, note) %>%
  as.data.frame() %>% print(row.names = FALSE)

# the raw CV distribution of each half, for the report
cat("\nraw CV by set (as_reported):\n")
bind_rows(prim %>% mutate(part = "primary"), pre %>% mutate(part = "preprints")) %>%
  group_by(part) %>%
  summarise(n = n(), p10 = quantile(cv, .10), median = median(cv), p90 = quantile(cv, .90),
            min = min(cv), max = max(cv), .groups = "drop") %>%
  mutate(across(where(is.numeric), ~ round(.x, 3))) %>% as.data.frame() %>% print(row.names = FALSE)

# ---- two diagnostics the comparison needs ---------------------------------
# The primary set is text-reported values only: every digitised group in the published sample was moved to
# the sensitivity set by the 2026-12-17 amendment. The preprints are four fifths digitised. So the headline
# contrast confounds the stratum with the route the number took, and the published sample can say how large
# that confound is, because it holds both routes.
cat("\nthe route the value took, within the published sample (as_reported):\n")
bind_rows(
  fit(d0 %>% filter(digitized_flag == 0) %>% select(all_of(keep)), "published, value from text", "as_reported"),
  fit(d0 %>% filter(digitized_flag == 1) %>% select(all_of(keep)), "published, value digitised", "as_reported"),
  fit(pre, "preprints (four fifths digitised)", "as_reported")
) %>% mutate(across(c(cv, ci_lo, ci_hi), ~ round(.x, 4))) %>%
  select(analysis, groups, studies, cv, ci_lo, ci_hi) %>% as.data.frame() %>% print(row.names = FALSE)

# And the unit mix differs: three fifths of the preprint groups report a percentage with no denominator.
cat("\nby unit category, published digitised against preprints (as_reported):\n")
by_unit <- function(dat, label) {
  dat %>% group_by(unit_category) %>% filter(n() >= 10, n_distinct(study_id) >= 5) %>%
    group_modify(~ fit(.x, label, "as_reported")) %>% ungroup()
}
bind_rows(by_unit(d0 %>% filter(digitized_flag == 1) %>% select(all_of(keep)), "published digitised"),
          by_unit(pre, "preprints")) %>%
  mutate(across(c(cv, ci_lo, ci_hi), ~ round(.x, 4))) %>%
  select(unit_category, analysis, groups, studies, cv, ci_lo, ci_hi) %>%
  arrange(unit_category, analysis) %>% as.data.frame() %>% print(row.names = FALSE)
