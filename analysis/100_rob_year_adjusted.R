# 100_rob_year_adjusted.R   (phase 7, post hoc: protocol amendment of 2026-12-29)
# Are the risk-of-bias signals of 65_metareg_rob.R explained by publication year?
#
# The worry is confounding by era: reporting quality improves over the period and reported variability
# falls, so an association between the two could be a time trend wearing a methodological costume. The
# two trends in fact run in opposite directions, because more recent studies report better AND report
# less variability, so era works against the signals rather than producing them. This script measures
# that instead of asserting it, by refitting each signal with the centred year as a covariate.
#
# Two rules make the comparison honest. The unadjusted model is refitted on the SAME subset as the
# adjusted one (only groups whose study has a recorded year), so the two rows differ by the covariate
# and nothing else; and the reference category is forced to "unclear" exactly as in 65_metareg_rob.R,
# so the ratios are comparable with metareg_rob.csv.
#
# This is a post hoc analysis. It is not pre-specified and the amendment of 2026-12-29 records it.
#
# Output: data/processed/analysis/metareg_rob_year.csv
# Run: Rscript analysis/100_rob_year_adjusted.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor)})
A <- "data/processed/analysis"
d0 <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(analysis_set == "primary", !is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1)
rob <- read_csv(file.path(A, "rob_by_study.csv"), show_col_types = FALSE)
art <- read_csv("data/processed/extraction/final_articles.csv", show_col_types = FALSE)

d0 <- d0 %>%
  left_join(rob, by = "study_id") %>%
  left_join(art %>% select(study_id = screen_id, study_year), by = "study_id") %>%
  mutate(study_year = suppressWarnings(as.numeric(study_year)))

cat(sprintf("%d primary groups / %d studies; %d groups have a publication year\n",
            nrow(d0), n_distinct(d0$study_id), sum(!is.na(d0$study_year))))

# Same scenario switch as every other script. Verified on 2026-12-29 to select the same 74 primary
# groups whether it reads disp_type or disp_type_std, so the exact match loses nothing here.
prep <- function(dat, scen) {
  if (scen == "sem_assumed") { i <- which(dat$disp_type_std == "sd" & dat$cv < 0.10)
    dat$sd[i] <- dat$sd[i] * sqrt(dat$n[i]) }
  dat
}

fit <- function(dat, form, label, scen) {
  es <- escalc(measure = "CVLN", mi = dat$mean_final, sdi = dat$sd, ni = dat$n)
  dd <- bind_cols(dat, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))
  vars <- all.vars(as.formula(paste("~", form)))
  dd <- dd %>% filter(if_all(all_of(vars), ~ !is.na(.x)))
  if (nrow(dd) < 10 || n_distinct(dd$study_id) < 5) return(NULL)
  m <- try(rma.mv(as.formula(paste("yi ~", form)), vi, random = ~ 1 | study_id/group_id,
                  data = dd, test = "t"), silent = TRUE)
  if (inherits(m, "try-error")) return(NULL)
  tibble(scenario = scen, model = label, term = rownames(m$beta),
         estimate = as.numeric(m$beta), ratio = exp(as.numeric(m$beta)),
         ci_lo = exp(m$ci.lb), ci_hi = exp(m$ci.ub), p = m$pval,
         k = m$k, studies = n_distinct(dd$study_id), qm_p = m$QMp)
}

signals <- c("low_domains", "syrcle_incomplete_outcome_data", "syrcle_blinding_outcome_assessment")
out <- list()
for (scen in c("as_reported", "sem_assumed")) {
  d <- prep(d0, scen) %>% filter(!is.na(study_year)) %>% mutate(year_c = study_year - mean(study_year))
  for (v in signals) {
    if (is.character(d[[v]]) || is.factor(d[[v]])) d[[v]] <- relevel(factor(d[[v]]), ref = "unclear")
    out[[length(out) + 1]] <- fit(d, v, paste0(v, " | unadjusted"), scen)
    out[[length(out) + 1]] <- fit(d, paste(v, "+ year_c"), paste0(v, " | year adjusted"), scen)
  }
  out[[length(out) + 1]] <- fit(d, "year_c", "year alone", scen)
}
res <- bind_rows(out)
write_csv(res, file.path(A, "metareg_rob_year.csv"))

cat("\nas_reported, the term of interest in each model:\n")
res %>% filter(scenario == "as_reported", term != "intrcpt", term != "year_c" | model == "year alone") %>%
  mutate(line = sprintf("  %-46s %-40s ratio=%.4f (%.3f-%.3f) p=%.4g",
                        model, term, ratio, ci_lo, ci_hi, p)) %>% pull(line) %>% cat(sep = "\n")
cat(sprintf("\n\nwrote %s (%d rows)\n", file.path(A, "metareg_rob_year.csv"), nrow(res)))
