# 69_moderators_adjusted.R   (phase 6, follows from 68_trend_shape.R)
# Taylor's law came out at slope 0.867 overall (95% CI 0.812-0.922), and as low as 0.548 for infarct expressed
# as a percentage of the contralateral hemisphere - significantly below 1 in every unit but % of brain. The CV
# is therefore not fully scale-free in this literature: larger infarcts carry systematically smaller CV.
#
# That creates a confound the review has to face. A stratum whose mean infarct is larger will show a lower CV
# for that reason alone, so "short occlusions are more variable" and "volatile anaesthesia is more variable"
# might both be restatements of "these produce smaller infarcts". This script refits each moderator with
# ln(mean infarct) as a covariate and reports the ratio before and after, so the two explanations can be told
# apart. A moderator that keeps its ratio is about reproducibility; one that collapses was about infarct size.
#
# Adjusting for the mean is not free of risk: the CV already has the mean in its denominator, so the covariate
# is not independent of the outcome, and over-adjustment can remove real signal. This is why both the adjusted
# and unadjusted estimates are reported and the unadjusted one remains the protocol's primary result.
#
# Output: data/processed/analysis/metareg_adjusted_for_mean.csv
# Run: Rscript analysis/69_moderators_adjusted.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor); library(tidyr)})
A <- "data/processed/analysis"
d0 <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(analysis_set == "primary", !is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1) %>%
  left_join(read_csv("data/processed/extraction/final_articles.csv", show_col_types = FALSE) %>%
              select(study_id = screen_id, year = study_year), by = "study_id") %>%
  mutate(year = suppressWarnings(as.numeric(year)))

lump <- function(x, min_n = 5, na_label = "not_reported") {
  x <- ifelse(is.na(x), na_label, as.character(x)); t <- table(x)
  x <- ifelse(x %in% names(t)[t < min_n], "other", x)
  factor(x) %>% relevel(ref = names(sort(table(x), decreasing = TRUE))[1])
}
prep <- function(dat, scen) {
  if (scen == "sem_assumed") { i <- which(dat$disp_type == "sd" & dat$cv < 0.10)
    dat$sd[i] <- dat$sd[i] * sqrt(dat$n[i]) }
  dat %>% mutate(
    species = lump(species), occl = lump(occlusion_method), infarct_method = lump(infarct_method),
    anaesth_class = lump(anaesthetic_class), unit = lump(unit_category), edema = lump(edema_correction_h),
    duration_band = lump(case_when(is.na(occlusion_duration_min) ~ NA_character_,
                                   occlusion_duration_min <= 45 ~ "<=45", occlusion_duration_min <= 60 ~ "60",
                                   occlusion_duration_min <= 90 ~ "90", TRUE ~ ">90")),
    year_c = year - 2010,
    # ln(mean) is centred WITHIN unit, so the covariate carries differences in infarct size and not the
    # difference in what the units measure (a volume in mm3 and a percentage are not on one scale).
    ln_mean = log(mean_final)) %>%
    group_by(unit_category) %>% mutate(ln_mean_c = ln_mean - mean(ln_mean, na.rm = TRUE)) %>% ungroup()
}

fit <- function(dat, form, label, scen, adj) {
  es <- escalc(measure = "CVLN", mi = dat$mean_final, sdi = dat$sd, ni = dat$n)
  dd <- bind_cols(dat, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))
  vars <- all.vars(as.formula(paste("~", form)))
  dd <- dd %>% filter(if_all(all_of(c(vars, if (adj) "ln_mean_c" else NULL)), ~ !is.na(.x)))
  if (nrow(dd) < 10 || n_distinct(dd$study_id) < 5) return(NULL)
  f <- paste("yi ~", form, if (adj) "+ ln_mean_c" else "")
  m <- try(rma.mv(as.formula(f), vi, random = ~ 1 | study_id/group_id, data = dd, test = "t"), silent = TRUE)
  if (inherits(m, "try-error")) return(NULL)
  tibble(scenario = scen, moderator = label, adjusted = adj, term = rownames(m$beta),
         ratio = exp(as.numeric(m$beta)), ci_lo = exp(m$ci.lb), ci_hi = exp(m$ci.ub),
         p = m$pval, k = m$k, qm_p = m$QMp)
}

mods <- c(duration = "duration_band", anaesthetic_class = "anaesth_class", occlusion = "occl",
          infarct_method = "infarct_method", species = "species", unit = "unit",
          edema_correction = "edema", year = "year_c")
out <- list()
for (scen in c("as_reported", "sem_assumed")) {
  d <- prep(d0, scen)
  for (nm in names(mods)) for (adj in c(FALSE, TRUE))
    out[[length(out) + 1]] <- fit(d, mods[[nm]], nm, scen, adj)
}
res <- bind_rows(out); write_csv(res, file.path(A, "metareg_adjusted_for_mean.csv"))

cmp <- res %>% filter(scenario == "as_reported", term != "intrcpt", term != "ln_mean_c") %>%
  select(moderator, term, adjusted, ratio, p) %>%
  pivot_wider(names_from = adjusted, values_from = c(ratio, p), names_sep = "_") %>%
  rename(ratio_unadj = ratio_FALSE, ratio_adj = ratio_TRUE, p_unadj = p_FALSE, p_adj = p_TRUE) %>%
  mutate(change_pct = 100 * (ratio_adj - ratio_unadj) / ratio_unadj)
cat("== each moderator before and after adjusting for ln(mean infarct), centred within unit ==\n")
cmp %>% mutate(across(c(ratio_unadj, ratio_adj), ~ round(.x, 3)),
               across(c(p_unadj, p_adj), ~ signif(.x, 2)), change_pct = round(change_pct, 1)) %>%
  arrange(moderator, term) %>% as.data.frame() %>% print(row.names = FALSE)
cat("\n== the covariate itself (how strongly CV falls as the infarct grows) ==\n")
res %>% filter(term == "ln_mean_c", scenario == "as_reported") %>%
  transmute(moderator, ratio = round(ratio, 3), ci = sprintf("%.2f-%.2f", ci_lo, ci_hi), p = signif(p, 2)) %>%
  as.data.frame() %>% print(row.names = FALSE)
cat(sprintf("\nwritten: %s/metareg_adjusted_for_mean.csv\n", A))
