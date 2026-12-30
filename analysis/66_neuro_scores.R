# 66_neuro_scores.R   (phase 6, protocol item 12.7)
# Variability of the neurological score in control groups, by scale. Scores are ordinal and bounded, so their
# CV is not comparable with the infarct-volume CV and is never pooled with it: a 0-4 scale cannot produce
# dispersion above its own range, and a control group scoring near the ceiling is compressed by the instrument
# rather than by the biology. The scales are therefore reported separately and only where at least 10 groups
# support an estimate, as the protocol requires.
#
# Two versions, because 355 groups report only a numeric range ("0-4", "0-5") without naming the scale. A 0-4
# scale in MCAO is almost certainly Zea-Longa's, but "almost certainly" is not what the article says, so:
#   strict   - unnamed scales stay their own category
#   assumed  - a plain 0-4 or 0-5 range is treated as Longa
# Both are reported. If they disagree, the strict one is the result and the difference is the uncertainty.
#
# Output: data/processed/analysis/neuro_cv.csv
# Run: Rscript analysis/66_neuro_scores.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor); library(stringr)})
A <- "data/processed/analysis"
d <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(analysis_set == "primary", !is.na(n), n > 1)

# The neurological dispersion field carries the value and its type together as free text ("0.3 SEM",
# "0.5 SD", "median 1 (IQR 1-1) at 48 h", "no deficit in any mouse", "figure only"), so it is parsed rather
# than coerced. Nothing is inferred in silence: a dispersion whose type is not stated stays "unclear" and is
# handled by the same dual scenario used for infarct volume, and median/IQR reports are set aside instead of
# being converted, because a bounded ordinal score does not satisfy the assumptions of those conversions.
num1 <- function(x) suppressWarnings(as.numeric(str_extract(x, "-?\\d*\\.?\\d+")))
d <- d %>% mutate(
  nsd_raw  = as.character(neuro_score_dispersion),
  nsm      = suppressWarnings(as.numeric(neuro_score_mean)),
  nsd_kind = case_when(
    is.na(nsd_raw) | str_detect(tolower(nsd_raw), "figure only")            ~ "no_value",
    str_detect(tolower(nsd_raw), "iqr|median|range|quartile")               ~ "median_iqr",
    str_detect(tolower(nsd_raw), "no deficit|none|all scored|identical")    ~ "zero_variance",
    str_detect(tolower(nsd_raw), "\\bsem\\b|standard error|s\\.e\\.m")   ~ "sem",
    str_detect(tolower(nsd_raw), "\\bsd\\b|standard deviation|s\\.d")     ~ "sd",
    TRUE                                                                     ~ "unclear"),
  nsd_val  = ifelse(nsd_kind %in% c("no_value", "median_iqr"), NA_real_, num1(nsd_raw)),
  nsd_val  = ifelse(nsd_kind == "zero_variance", 0, nsd_val))
cat("how the neurological dispersion is reported:\n")
d %>% filter(!is.na(nsm)) %>% count(nsd_kind, name = "groups") %>% arrange(desc(groups)) %>%
  as.data.frame() %>% print(row.names = FALSE)

# A dispersion of exactly zero means every animal scored the same, which is a floor or ceiling effect of the
# instrument, not a measurement of biological variability. The CV is then 0 and tells us nothing about
# variability, so these are counted and set aside rather than averaged in.
zero_n <- sum(d$nsd_val == 0, na.rm = TRUE)
d <- d %>% filter(!is.na(nsm), nsm > 0, !is.na(nsd_val), nsd_val > 0)
cat(sprintf("\n%d control groups usable (%d further groups report zero dispersion - every animal scored\n  identically - and are set aside as instrument floor/ceiling, not biology)\n",
            nrow(d), zero_n))
cat(sprintf("in %d studies\n", n_distinct(d$study_id)))

# A score sitting at or very near the top of its scale has no room to vary; flag rather than drop.
rng_top <- function(x) { m <- str_match(tolower(x), "(\\d+)\\s*-\\s*(\\d+)")
                         suppressWarnings(as.numeric(m[, 3])) }
d <- d %>% mutate(scale_top = rng_top(neuro_score_scale),
                  near_ceiling = !is.na(scale_top) & nsm >= 0.9 * scale_top,
                  cv_neuro = nsd_val / nsm)

assumed <- function(h, raw) ifelse(h == "unnamed_point_scale" &
                                   str_detect(tolower(raw), "^\\s*0\\s*-\\s*[45]\\s*$"), "Longa", h)
d <- d %>% mutate(scale_strict = neuro_score_scale_h,
                  scale_assumed = assumed(neuro_score_scale_h, neuro_score_scale))

est <- function(dat, label, version, scen = "as_reported") {
  # dual scenario: anything labelled SEM, or left unclear, is converted to SD under sem_assumed
  sdi <- dat$nsd_val
  if (scen == "sem_assumed") { i <- dat$nsd_kind %in% c("sem", "unclear"); sdi[i] <- sdi[i] * sqrt(dat$n[i]) }
  es <- escalc(measure = "CVLN", mi = dat$nsm, sdi = sdi, ni = dat$n)
  dd <- bind_cols(dat, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))
  if (nrow(dd) < 10 || n_distinct(dd$study_id) < 5)
    return(tibble(version = version, scale = label, groups = nrow(dd), studies = n_distinct(dd$study_id),
                  est = NA_real_, ci_lo = NA_real_, ci_hi = NA_real_, i2 = NA_real_,
                  median_cv = median(dd$cv_neuro, na.rm = TRUE), pct_near_ceiling = 100 * mean(dd$near_ceiling),
                  note = "below the reporting threshold (10 groups / 5 studies)"))
  m <- try(rma.mv(yi, vi, random = ~ 1 | study_id/group_id, data = dd, test = "t"), silent = TRUE)
  if (inherits(m, "try-error"))
    return(tibble(version = version, scale = label, groups = nrow(dd), studies = n_distinct(dd$study_id),
                  est = NA_real_, ci_lo = NA_real_, ci_hi = NA_real_, i2 = NA_real_,
                  median_cv = median(dd$cv_neuro, na.rm = TRUE), pct_near_ceiling = 100 * mean(dd$near_ceiling),
                  note = "model did not converge"))
  w <- 1 / dd$vi; tot <- sum(m$sigma2) + (m$k - 1) * sum(w) / (sum(w)^2 - sum(w^2))
  tibble(version = version, scale = label, groups = m$k, studies = n_distinct(dd$study_id),
         est = exp(m$b[1]), ci_lo = exp(m$ci.lb), ci_hi = exp(m$ci.ub),
         i2 = 100 * sum(m$sigma2) / tot, median_cv = median(dd$cv_neuro, na.rm = TRUE),
         pct_near_ceiling = 100 * mean(dd$near_ceiling), note = NA_character_)
}

res <- bind_rows(lapply(c("as_reported", "sem_assumed"), function(sc) bind_rows(
  est(d, "ALL scales", "strict", sc) %>% mutate(scenario = sc),
  bind_rows(lapply(sort(unique(d$scale_strict)),
            function(s) est(d %>% filter(scale_strict == s), s, "strict", sc) %>% mutate(scenario = sc))),
  est(d, "ALL scales", "assumed", sc) %>% mutate(scenario = sc),
  bind_rows(lapply(sort(unique(d$scale_assumed)),
            function(s) est(d %>% filter(scale_assumed == s), s, "assumed", sc) %>% mutate(scenario = sc))))))
write_csv(res, file.path(A, "neuro_cv.csv"))

cat("\n== CV of the neurological score, by scale ==\n")
res %>% mutate(across(c(est, ci_lo, ci_hi, median_cv), ~ round(.x, 3)),
               across(c(i2, pct_near_ceiling), ~ round(.x, 1))) %>%
  select(scenario, version, scale, groups, studies, est, ci_lo, ci_hi, i2, pct_near_ceiling, note) %>%
  as.data.frame() %>% print(row.names = FALSE)
cat(sprintf("\nnear the ceiling of their own scale: %d of %d groups (%.0f%%)\n",
            sum(d$near_ceiling), nrow(d), 100 * mean(d$near_ceiling)))
cat(sprintf("written: %s/neuro_cv.csv\n", A))
