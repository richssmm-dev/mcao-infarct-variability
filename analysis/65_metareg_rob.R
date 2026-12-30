# 65_metareg_rob.R   (phase 6, protocol item 11 and 12.5)
# Risk of bias and reporting quality as moderators of the coefficient of variation. The protocol specifies the
# CAMARADES score as a continuous moderator; this adds the ten SYRCLE domains individually, each as a
# three-level factor, because "unclear" dominates and collapsing it into either judgement would invent a
# finding. Every model is the same multilevel CVLN model used elsewhere (study / group random intercepts,
# Knapp-Hartung), so the ratios are comparable with metareg_univariate.csv.
#
# Reading these: a ratio below 1 means LOWER reported variability in that category. Lower is not better here.
# A study that fails to describe its methods, or that loses animals it never mentions, can report a tighter
# control group than it truly had, so a protective-looking ratio may be a reporting artefact rather than
# better science. The attrition analysis (55_secondary_outcomes.R) already showed that direction.
#
# Output: data/processed/analysis/metareg_rob.csv
# Run: Rscript analysis/65_metareg_rob.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor); library(tidyr); library(purrr)})
A <- "data/processed/analysis"
d0 <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(analysis_set == "primary", !is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1)
rob <- read_csv(file.path(A, "rob_by_study.csv"), show_col_types = FALSE)
d0 <- d0 %>% left_join(rob, by = "study_id")
cat(sprintf("%d groups / %d studies; risk of bias joined for %d groups\n",
            nrow(d0), n_distinct(d0$study_id), sum(!is.na(d0$camarades_score))))

prep <- function(dat, scen) {
  if (scen == "sem_assumed") { i <- which(dat$disp_type == "sd" & dat$cv < 0.10)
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
  tibble(scenario = scen, moderator = label, term = rownames(m$beta),
         estimate = as.numeric(m$beta), ratio = exp(as.numeric(m$beta)),
         ci_lo = exp(m$ci.lb), ci_hi = exp(m$ci.ub), p = m$pval,
         k = m$k, studies = n_distinct(dd$study_id),
         qm_p = m$QMp, r2 = if (is.null(m$R2)) NA_real_ else m$R2)
}

dom <- grep("^syrcle_", names(d0), value = TRUE)
out <- list()
for (scen in c("as_reported", "sem_assumed")) {
  d <- prep(d0, scen)
  # CAMARADES: continuous as the protocol specifies, then in thirds so a non-linear pattern is visible
  out[[length(out) + 1]] <- fit(d %>% mutate(cam_c = camarades_score - 5), "cam_c", "camarades_continuous", scen)
  out[[length(out) + 1]] <- fit(d %>% mutate(cam_band = cut(camarades_score, c(-1, 3, 5, 10),
                                 labels = c("0-3", "4-5", "6-10"))) %>%
                                 mutate(cam_band = relevel(factor(cam_band), ref = "4-5")),
                                "cam_band", "camarades_band", scen)
  out[[length(out) + 1]] <- fit(d %>% mutate(lowdom = low_domains), "lowdom", "n_low_risk_domains", scen)
  for (v in dom) {
    dd <- d %>% mutate(.x = factor(tolower(.data[[v]])))
    if (n_distinct(dd$.x, na.rm = TRUE) < 2) next
    big <- names(sort(table(dd$.x), decreasing = TRUE))[1]
    dd$.x <- relevel(dd$.x, ref = big)
    out[[length(out) + 1]] <- fit(dd, ".x", v, scen)
  }
}
res <- bind_rows(out)
write_csv(res, file.path(A, "metareg_rob.csv"))

cat("\n== as reported: overall test per moderator ==\n")
res %>% filter(scenario == "as_reported") %>% group_by(moderator) %>%
  summarise(k = first(k), studies = first(studies), qm_p = first(qm_p), .groups = "drop") %>%
  arrange(qm_p) %>% mutate(qm_p = signif(qm_p, 3)) %>% as.data.frame() %>% print(row.names = FALSE)
cat("\n== contrasts with p < 0.05 (as reported) ==\n")
res %>% filter(scenario == "as_reported", term != "intrcpt", p < 0.05) %>%
  transmute(moderator, term = sub("^\\.x", "", term), ratio = round(ratio, 3),
            ci = sprintf("%.2f-%.2f", ci_lo, ci_hi), p = signif(p, 2), k) %>%
  arrange(p) %>% as.data.frame() %>% print(row.names = FALSE)
cat(sprintf("\nwritten: %s/metareg_rob.csv (%d rows)\n", A, nrow(res)))
