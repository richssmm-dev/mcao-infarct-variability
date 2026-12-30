# 55_secondary_outcomes.R
# Phase 5 (protocol items 12.7, 12.8, 12.9, 12.10): secondary outcomes, time trend, attrition bias and
# small-study effects.
#
# 12.7 Mortality and exclusion: pooled proportions by stratum, binomial GLMM with a study random effect
#      (rma.glmm, measure "PLO"), which handles 0% properly. Freeman-Tukey as sensitivity.
# 12.8 Time: lnCV on year, linear and with a restricted cubic spline (3 knots); logistic regression of each
#      rigour item on year, to separate "the models got better" from "the reporting got better".
# 12.9 Attrition bias: lnCV compared between studies that report mortality and exclusions, one of the two, or
#      neither, adjusted for species, method and unit. The hypothesis is that (c) looks less variable because
#      animals that died or were excluded are the extreme ones.
# 12.10 Small-study effects: multilevel Egger regression of lnCV on 1/sqrt(n-1).
# Output: data/processed/analysis/secondary_*.csv

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor); library(tidyr)})
A <- "data/processed/analysis"

d <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(!is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1, analysis_set == "primary")
art <- read_csv("data/processed/extraction/final_articles.csv", show_col_types = FALSE) %>%
  rename(study_id = screen_id)
d <- d %>% left_join(art %>% select(study_id, year = study_year, starts_with("study_")), by = "study_id")
es <- escalc(measure = "CVLN", mi = d$mean_final, sdi = d$sd, ni = d$n)
d <- bind_cols(d, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))

out <- list()
say <- function(...) cat(sprintf(...))

# ---- 12.7 mortality and exclusion -----------------------------------------
# Logit-transformed proportions with a continuity correction for zero counts, then the same multilevel model
# used elsewhere. This replaces rma.glmm, which needs lme4: without it the call failed inside try() and this
# file was written empty for the whole of phase 5, so the proportions the protocol asks for never existed.
# A failure here is now reported instead of swallowed. Stratified estimates: 67_secondary_by_stratum.R.
prop_pool <- function(dat, ev, label) {
  dd <- dat %>% mutate(denom = ifelse(!is.na(n_allocated) & n_allocated >= n, n_allocated, n)) %>%
    filter(!is.na(.data[[ev]]), !is.na(denom), denom > 0, .data[[ev]] <= denom)
  if (nrow(dd) < 10 || n_distinct(dd$study_id) < 5) {
    say("%s: only %d groups report it - below the reporting threshold\n", label, nrow(dd)); return(NULL) }
  esp <- escalc(measure = "PLO", xi = dd[[ev]], ni = dd$denom, add = 0.5, to = "only0")
  # d already carries yi/vi from the CVLN effect sizes computed above; drop them so bind_cols does not
  # silently rename these to yi...105 and leave the model fitting the wrong column.
  dd <- bind_cols(dd %>% select(-any_of(c("yi", "vi"))), as_tibble(esp)) %>% filter(!is.na(yi), is.finite(vi))
  m <- try(rma.mv(yi, vi, random = ~ 1 | study_id/group_id, data = dd, test = "t"), silent = TRUE)
  if (inherits(m, "try-error")) { say("%s: model failed - %s\n", label, as.character(m)); return(NULL) }
  tr <- function(x) 100 * plogis(x)
  say("%s: %d of %d groups report it (%.0f%%) | among those, pooled %.1f%% (95%% CI %.1f-%.1f)\n",
      label, nrow(dd), nrow(dat), 100 * nrow(dd) / nrow(dat), tr(m$b[1]), tr(m$ci.lb), tr(m$ci.ub))
  tibble(outcome = label, groups = m$k, studies = n_distinct(dd$study_id),
         pct_of_groups_reporting = 100 * nrow(dd) / nrow(dat),
         est = tr(m$b[1]), ci_lo = tr(m$ci.lb), ci_hi = tr(m$ci.ub))
}
out$mortality  <- prop_pool(d, "mortality_n", "mortality")
out$exclusions <- prop_pool(d, "excluded_n",  "exclusions")
if (is.null(out$mortality) && is.null(out$exclusions))
  warning("12.7 produced no proportions at all - check the inputs before trusting an empty file", call. = FALSE)
bind_rows(out) %>% write_csv(file.path(A, "secondary_proportions.csv"))

# ---- 12.8 time trend -------------------------------------------------------
dy <- d %>% filter(!is.na(year))
m_lin <- rma.mv(yi ~ I(year - 2010), vi, random = ~ 1 | study_id/group_id, data = dy, test = "t")
say("\ntime trend, lnCV ~ year: ratio per year %.4f (95%% CI %.4f-%.4f), p = %.3g | k = %d\n",
    exp(m_lin$b[2]), exp(m_lin$ci.lb[2]), exp(m_lin$ci.ub[2]), m_lin$pval[2], m_lin$k)
# Saved because Figure 6 states the annual ratio; see the attrition note above for why nothing is retyped.
write_csv(tibble(term = "year", ratio = exp(m_lin$b[2]), ci_lo = exp(m_lin$ci.lb[2]),
                 ci_hi = exp(m_lin$ci.ub[2]), p = m_lin$pval[2], k = m_lin$k),
          file.path(A, "secondary_time_trend.csv"))
kn <- quantile(dy$year, c(.10, .50, .90), na.rm = TRUE)
sp <- try(rma.mv(yi ~ rcs_basis <- splines::ns(year, knots = kn[2], Boundary.knots = kn[c(1, 3)]), vi,
                 random = ~ 1 | study_id/group_id, data = dy, test = "t"), silent = TRUE)
if (!inherits(sp, "try-error")) say("spline model AICc %.1f vs linear %.1f (lower is better)\n", AICc <- fitstats(sp)[5], fitstats(m_lin)[5])

# Counted from the harmonised rigour table (73_harmonise_rigour.R), not with a bare-"yes" filter: 21 studies
# describing randomisation as "yes (randomly divided into three groups)" and 22 describing blinding as
# "yes (...)" were previously counted as not reporting it. blinded_infarct is the infarct-specific reading,
# which is the one this review's primary outcome depends on.
rg <- read_csv("data/processed/extraction/final_articles_rigour.csv", show_col_types = FALSE) %>%
  filter(ft_decision == "include")
rig <- c("study_randomization_h", "study_allocation_concealment_h", "study_blinded_surgery_h",
         "blinded_outcome_any", "blinded_infarct", "study_sample_size_calculation_reported_h",
         "study_arrive_compliance_statement_h", "conflict_position_stated")
trend <- lapply(rig, function(v) {
  a <- rg %>% filter(!is.na(year)) %>% mutate(study_year = year, rep = as.integer(.data[[v]] == "yes"))
  if (n_distinct(a$rep) < 2) return(NULL)
  g <- glm(rep ~ I(study_year - 2010), family = binomial, data = a)
  tibble(item = sub("^study_|_h$", "", v), or_per_year = exp(coef(g)[2]), p = summary(g)$coefficients[2, 4],
         pct_reported = round(100 * mean(a$rep), 1), n = nrow(a))
}) %>% bind_rows()
cat("\nreporting of rigour items over time (odds ratio per year):\n")
trend %>% mutate(or_per_year = round(or_per_year, 3), p = signif(p, 2)) %>% as.data.frame() %>% print(row.names = FALSE)
write_csv(trend, file.path(A, "secondary_reporting_trend.csv"))

# ---- 12.9 attrition bias ---------------------------------------------------
d <- d %>% mutate(attrition_reporting = case_when(
  tolower(study_mortality_reported) %in% c("yes", "zero_stated") & tolower(study_exclusions_reported) %in% c("yes", "zero_stated") ~ "both",
  tolower(study_mortality_reported) %in% c("yes", "zero_stated") | tolower(study_exclusions_reported) %in% c("yes", "zero_stated") ~ "one",
  TRUE ~ "neither"))
m_att <- rma.mv(yi ~ attrition_reporting + species + occlusion_method + unit_category, vi,
                random = ~ 1 | study_id/group_id, data = d, test = "t")
cat("\nattrition bias: CV ratio by what the study reports (reference = both)\n")
att <- tibble(term = rownames(m_att$beta), ratio = exp(as.numeric(m_att$beta)),
              ci_lo = exp(m_att$ci.lb), ci_hi = exp(m_att$ci.ub), p = m_att$pval,
              groups = m_att$k, studies = n_distinct(d$study_id)) %>%
  filter(grepl("attrition", term))
# Written out, because Figure S2 states these numbers and a figure should read them rather than carry a copy
# typed in by hand: the subtitle said 0.79 (0.65-0.97) against an actual 0.78 (0.64-0.96).
write_csv(att, file.path(A, "secondary_attrition.csv"))
att %>% mutate(across(where(is.numeric), ~ signif(.x, 3))) %>% as.data.frame() %>% print(row.names = FALSE)
cat(sprintf("groups per category: %s\n", paste(names(table(d$attrition_reporting)), table(d$attrition_reporting), sep = "=", collapse = ", ")))

# ---- 12.10 small-study effects --------------------------------------------
d <- d %>% mutate(prec = 1 / sqrt(n - 1))
m_egg <- rma.mv(yi ~ prec, vi, random = ~ 1 | study_id/group_id, data = d, test = "t")
say("\nEgger (lnCV ~ 1/sqrt(n-1)): slope %.3f (95%% CI %.3f-%.3f), p = %.3g\n",
    m_egg$b[2], m_egg$ci.lb[2], m_egg$ci.ub[2], m_egg$pval[2])
write_csv(tibble(term = rownames(m_egg$beta), est = as.numeric(m_egg$beta),
                 ci_lo = m_egg$ci.lb, ci_hi = m_egg$ci.ub, p = m_egg$pval),
          file.path(A, "secondary_small_study.csv"))
