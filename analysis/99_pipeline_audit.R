# 99_pipeline_audit.R
# Two problems found while building S8, measured here and changed nowhere.
#
# This script does not touch the analysis dataset or any published estimate. It rebuilds the SD column
# under alternative rules, fits the same model, and prints what each rule would be worth, so the PI can
# decide whether the pipeline should change.
#
# Problem 1. to_sd matches disp_type exactly against "sd", "sem" and "ci". The digitisation wrote the type
#   as free text - "sem (assumed from legend)", "sd (per caption)", "error bar (upper cap)" - so those rows
#   get no SD and drop out. They are all in the digitised half, so no published estimate moves; what moves
#   is every analysis that rests on the digitised set, S1 and S8 among them.
#
# Problem 2. Groups whose dispersion could not be identified carry disp_type = "unclear" and get no SD, so
#   they are out of the main analysis, which is what protocol item 10.3.1 asks for. But item 12.6.3 asks
#   for a sensitivity analysis that puts them back, once reading every one as an SD and once as a SEM, and
#   S3 as implemented does not do that: it refits the primary set under the scenario switch, which only
#   ever touches groups already labelled SD. The ambiguous groups never enter any analysis at all.
#
# Output: data/processed/analysis/pipeline_audit.csv

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor); library(stringr); library(tidyr)})
A <- "data/processed/analysis"
d <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE)

fit <- function(dat, label) {
  dat <- dat %>% filter(!is.na(mean_final), mean_final > 0, !is.na(sd2), sd2 > 0, !is.na(n), n > 1)
  if (nrow(dat) < 10 || n_distinct(dat$study_id) < 5)
    return(tibble(analysis = label, groups = nrow(dat), studies = n_distinct(dat$study_id),
                  cv = NA_real_, ci_lo = NA_real_, ci_hi = NA_real_))
  es <- escalc(measure = "CVLN", mi = dat$mean_final, sdi = dat$sd2, ni = dat$n)
  dat <- bind_cols(dat, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))
  m <- rma.mv(yi, vi, random = ~ 1 | study_id/group_id, data = dat, method = "REML", test = "t")
  tibble(analysis = label, groups = nrow(dat), studies = n_distinct(dat$study_id),
         cv = exp(m$b[1]), ci_lo = exp(m$ci.lb), ci_hi = exp(m$ci.ub))
}

# the type a free-text label is trying to say, or NA when it is not trying to say one
read_type <- function(t) {
  t <- str_trim(str_to_lower(replace_na(t, "")))
  case_when(
    str_detect(t, "^sem\\b") | str_detect(t, "^se\\b")        ~ "sem",
    str_detect(t, "^sd\\b")                                   ~ "sd",
    str_detect(t, "^ci\\b") | str_detect(t, "95% ci")         ~ "ci",
    TRUE                                                      ~ NA_character_)
}

sd_from <- function(type, value, n) {
  out <- rep(NA_real_, length(value))
  ok <- !is.na(type) & !is.na(value) & !is.na(n) & n > 1
  out[ok & type == "sd"]  <- value[ok & type == "sd"]
  out[ok & type == "sem"] <- value[ok & type == "sem"] * sqrt(n[ok & type == "sem"])
  i <- ok & type == "ci"
  out[i] <- sqrt(n[i]) * (2 * value[i]) / (2 * qt(0.975, n[i] - 1))
  out
}

res <- list()

# ---- problem 1: the free-text labels in the digitised half ----------------
dig <- d %>% filter(digitized_flag == 1)
dig$sd2 <- dig$sd
res[[length(res) + 1]] <- fit(dig, "digitised, as the pipeline reads it")
rescued <- read_type(dig$disp_type)
dig$sd2 <- coalesce(dig$sd, sd_from(rescued, dig$disp_raw, dig$n))
res[[length(res) + 1]] <- fit(dig, "digitised, free-text labels read")
cat(sprintf("problem 1: %d digitised rows gain an SD when the label's prefix is read\n",
            sum(is.na(dig$sd) & !is.na(dig$sd2))))

# ---- problem 2: the ambiguous groups ---------------------------------------
prim <- d %>% filter(analysis_set == "primary") %>% mutate(sd2 = sd)
amb  <- d %>% filter(analysis_set == "primary", str_to_lower(disp_type) == "unclear",
                     !is.na(disp_raw), !is.na(n), n > 1, !is.na(mean_final), mean_final > 0)
cat(sprintf("problem 2: %d ambiguous groups in the primary set carry a mean, a dispersion and an n\n",
            nrow(amb)))
res[[length(res) + 1]] <- fit(prim, "primary set (the published estimate)")
res[[length(res) + 1]] <- fit(bind_rows(prim, amb %>% mutate(sd2 = disp_raw)),
                              "S3 as the protocol asks: + ambiguous read as SD")
res[[length(res) + 1]] <- fit(bind_rows(prim, amb %>% mutate(sd2 = disp_raw * sqrt(n))),
                              "S3 as the protocol asks: + ambiguous read as SEM")
res[[length(res) + 1]] <- fit(amb %>% mutate(sd2 = disp_raw), "the ambiguous groups alone, as SD")
res[[length(res) + 1]] <- fit(amb %>% mutate(sd2 = disp_raw * sqrt(n)), "the ambiguous groups alone, as SEM")

# ---- what problem 1 costs the analyses that rest on the digitised half ----
whole <- d %>% mutate(sd2 = sd)
res[[length(res) + 1]] <- fit(whole, "whole dataset (the S8 row in 59_sensitivity)")
whole$sd2 <- coalesce(whole$sd, sd_from(read_type(whole$disp_type), whole$disp_raw, whole$n))
res[[length(res) + 1]] <- fit(whole, "whole dataset, free-text labels read")

# and what it does to the reference the preprint comparison is measured against
pp <- read_csv("data/processed/sr_preprints/s8_input.csv", show_col_types = FALSE) %>%
  mutate(n = n_analyzed, mean_final = infarct_mean,
         sd2 = sd_from(dispersion_type, dispersion_value, n_analyzed), study_id = study_id)
res[[length(res) + 1]] <- fit(pp, "preprints, for the same comparison")

out <- bind_rows(res)
write_csv(out, file.path(A, "pipeline_audit.csv"))
out %>% mutate(across(c(cv, ci_lo, ci_hi), ~ round(.x, 4))) %>% as.data.frame() %>% print(row.names = FALSE)
