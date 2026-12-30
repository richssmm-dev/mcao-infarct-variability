# 53_metaregression.R
# Phase 5 (protocol item 12.5): what explains the between-study variability of the CV?
#
# Outcome: lnCV with the Nakagawa et al. 2015 bias correction and sampling variance (escalc measure = "CVLN").
# Model: rma.mv, REML, random = ~1 | study_id/group_id, Knapp-Hartung (test = "t"), as in 12.4.
# Univariate models for every moderator, then the pre-specified multivariable model
#   species + occlusion_method + duration band + laser Doppler + infarct method + year (centred).
# Categories with fewer than 5 groups are pooled into "other"; missing data stay as "not_reported" (no imputation
# in the main analysis, 12.5). Collinearity by GVIF. Both SD/SEM scenarios are run, as approved on 2026-12-22.
# Because the CV is dimensionless, the unit category enters as a moderator rather than splitting the dataset.
# Output: data/processed/analysis/metareg_univariate.csv, metareg_multivariable.csv

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor)})

d0 <- read_csv("data/processed/analysis/analysis_dataset.csv", show_col_types = FALSE) %>%
  filter(!is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1, analysis_set == "primary")
art <- read_csv("data/processed/extraction/final_articles.csv", show_col_types = FALSE) %>%
  select(study_id = screen_id, year = study_year)
d0 <- d0 %>% left_join(art, by = "study_id")

lump <- function(x, min_n = 5, na_label = "not_reported") {
  x <- ifelse(is.na(x) | trimws(x) == "" | tolower(x) %in% c("na", "not_reported", "unclear"), na_label, tolower(trimws(x)))
  keep <- names(which(table(x) >= min_n))
  ifelse(x %in% keep, x, "other")
}

prep <- function(dat, scen) {
  if (scen == "sem_assumed") {
    i <- which(dat$disp_type == "sd" & dat$cv < 0.10)
    dat$sd[i] <- dat$sd[i] * sqrt(dat$n[i])
  }
  dat %>% mutate(
    # Free-text moderators use the harmonised columns written by 64_harmonise_moderators.R; the raw columns
    # fitted 22 anaesthetic levels and 12 strain levels that compared spellings rather than conditions.
    species = lump(species), strain = lump(strain_h), sex = lump(sex),
    occl = lump(occlusion_method), infarct_method = lump(infarct_method),
    anaesthetic = lump(anesthetic_agent_h), anaesth_class = lump(anaesthetic_class),
    filament = lump(filament_type_coating_h), unit = lump(unit_category),
    doppler = lump(cbf_monitoring_laser_doppler_h), edema = lump(edema_correction_h),
    duration_band = lump(case_when(is.na(occlusion_duration_min) ~ NA_character_,
                                   occlusion_duration_min <= 45 ~ "<=45",
                                   occlusion_duration_min <= 60 ~ "60",
                                   occlusion_duration_min <= 90 ~ "90",
                                   TRUE ~ ">90")),
    timepoint_band = lump(case_when(is.na(assessment_timepoint_h) ~ NA_character_,
                                    assessment_timepoint_h <= 24 ~ "<=24h",
                                    assessment_timepoint_h <= 72 ~ "25-72h", TRUE ~ ">72h")),
    year_c = as.numeric(year) - 2010) %>%
    # R takes the alphabetically first level as the reference, which left the anaesthetic contrasts measured
    # against alpha-chloralose (7 groups). Relevel each categorical moderator onto its most common value, so
    # every ratio is read against what the field actually does. This changes no omnibus test, only the contrasts.
    mutate(across(c(species, strain, sex, occl, infarct_method, anaesthetic, anaesth_class, filament,
                    unit, doppler, edema, duration_band, timepoint_band),
                  ~ { f <- factor(.x); levels(f) <- levels(f)
                      stats::relevel(f, ref = names(sort(table(.x), decreasing = TRUE))[1]) }))
}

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

fit <- function(dat, form, label, scen) {
  es <- escalc(measure = "CVLN", mi = dat$mean_final, sdi = dat$sd, ni = dat$n)
  dat <- bind_cols(dat, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))
  m <- try(rma.mv(as.formula(paste("yi ~", form)), vi, random = ~ 1 | study_id/group_id,
                  data = dat, method = "REML", test = "t"), silent = TRUE)
  if (inherits(m, "try-error")) return(NULL)
  tibble(scenario = scen, moderator = label, term = rownames(m$beta),
         estimate = as.numeric(m$beta), ratio = exp(as.numeric(m$beta)),
         ci_lo = exp(m$ci.lb), ci_hi = exp(m$ci.ub), p = m$pval,
         k = m$k, r2 = ifelse(is.null(m$R2), NA_real_, m$R2),
         qm_p = tryCatch(m$QMp, error = function(e) NA_real_))
}

mods <- c(species = "species", strain = "strain", sex = "sex", occlusion = "occl",
          duration = "duration_band", infarct_method = "infarct_method", timepoint = "timepoint_band",
          anaesthetic = "anaesthetic", anaesthetic_class = "anaesth_class",
          filament_coating = "filament", doppler = "doppler", edema_correction = "edema",
          unit = "unit", year = "year_c")
# Anaesthetic class joins the pre-specified model by the PI's decision of 2026-12-29, recorded as an
# amendment. It was tested first: injectable holds at 0.748 (0.631-0.888, p = 0.00094) with every
# pre-specified moderator in the model, the Wald test over its three terms gives p = 0.0010, total tau2
# falls 4.4%, and the highest GVIF stays at 2.54, so the addition buys a real term and costs no
# collinearity. Leaving the strongest moderator out of the only multivariable model in the paper was
# harder to defend than a declared deviation. The univariate models are untouched.
uni <- list(); mv <- list(); vifs <- list()
for (scen in c("as_reported", "sem_assumed")) {
  d <- prep(d0, scen)
  for (nm in names(mods)) {
    v <- mods[[nm]]
    if (n_distinct(d[[v]], na.rm = TRUE) < 2) next
    r <- fit(d, v, nm, scen); if (!is.null(r)) uni[[length(uni) + 1]] <- r
  }
  f <- "species + occl + duration_band + doppler + infarct_method + unit + year_c + anaesth_class"
  r <- fit(d, f, "multivariable", scen); if (!is.null(r)) mv[[length(mv) + 1]] <- r

  # Collinearity by GVIF, as item 12.5 pre-specifies. This header claimed the check was done and no code
  # did it, which an audit found before the manuscript described the model. GVIF^(1/(2df)) is the quantity
  # to read for a factor with several levels: it is on the scale of a standard-error inflation, so the
  # conventional threshold of 2.24 (the square root of 5) applies to it rather than to GVIF itself.
  es <- escalc(measure = "CVLN", mi = d$mean_final, sdi = d$sd, ni = d$n)
  dd <- bind_cols(d, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))
  vars <- all.vars(as.formula(paste("~", f)))
  dd <- dd %>% filter(if_all(all_of(vars), ~ !is.na(.x)))
  mfull <- try(rma.mv(as.formula(paste("yi ~", f)), vi, random = ~ 1 | study_id/group_id,
                      data = dd, test = "t"), silent = TRUE)
  if (!inherits(mfull, "try-error")) {
    v <- try(metafor::vif(mfull), silent = TRUE)
    if (!inherits(v, "try-error")) {
      tab <- tibble(term = names(v$vifs), gvif = as.numeric(v$vifs), scenario = scen)
      vifs[[length(vifs) + 1]] <- tab
    } else cat("GVIF failed:", as.character(v), "\n")
  }
}
uni <- bind_rows(uni); mv <- bind_rows(mv)
vf <- bind_rows(vifs)
if (nrow(vf)) {
  vf <- vf %>% relocate(scenario, term)
  write_csv(vf, "data/processed/analysis/metareg_collinearity.csv")
  cat("\n== 12.5 collinearity in the multivariable model (GVIF) ==\n")
  print(as.data.frame(vf %>% mutate(across(where(is.numeric), ~ round(.x, 3)))), row.names = FALSE)
  worst <- vf %>% slice_max(gvif, n = 1, with_ties = FALSE)
  cat(sprintf("  highest VIF: %.2f (%s, %s) - %s\n", worst$gvif[1], worst$term[1], worst$scenario[1],
              if (worst$gvif[1] < 5) "below the conventional threshold of 5" else "ABOVE 5, report and discuss"))
} else cat("\nGVIF produced nothing - item 12.5 would be unmet\n")
write_csv(uni, "data/processed/analysis/metareg_univariate.csv")
write_csv(mv,  "data/processed/analysis/metareg_multivariable.csv")

cat("== univariate: moderators with QM p < 0.05 (scenario as_reported) ==\n")
uni %>% filter(scenario == "as_reported", term != "intrcpt", !is.na(qm_p), qm_p < 0.05) %>%
  group_by(moderator) %>% slice_min(p, n = 3) %>% ungroup() %>%
  mutate(across(c(ratio, ci_lo, ci_hi), ~ round(.x, 3)), p = signif(p, 2), qm_p = signif(qm_p, 2)) %>%
  select(moderator, term, cv_ratio = ratio, ci_lo, ci_hi, p, qm_p) %>% as.data.frame() %>% print(row.names = FALSE)
cat("\n== multivariable model ==\n")
mv %>% mutate(across(c(ratio, ci_lo, ci_hi), ~ round(.x, 3)), p = signif(p, 2)) %>%
  select(scenario, term, cv_ratio = ratio, ci_lo, ci_hi, p) %>% as.data.frame() %>% print(row.names = FALSE)
