# 71_confidence.R   (phase 6, protocol item 14)
# Confidence in the evidence, per stratum. GRADE does not apply - there is no intervention effect here - so the
# protocol specifies a description built from five things: how many groups and studies support the estimate,
# how wide its prediction interval is, what share of its values were digitised from figures or converted from
# another dispersion measure, and the risk of bias of its studies.
#
# The rating is a transparent rule, not a judgement call dressed up as one. Each criterion is scored 0, 1 or 2
# and the total maps to high / moderate / low / very low. The thresholds are stated here so a reader can
# disagree with them and recompute: that is the point of writing them down rather than asserting a grade.
#
#   size            2: >= 50 groups AND >= 30 studies | 1: >= 20 and >= 10 | 0: below that
#   precision       2: prediction interval spans < 3-fold | 1: < 6-fold | 0: wider
#   directness      2: < 10% of values digitised or converted | 1: < 40% | 0: more
#   risk of bias    2: >= 20% of studies low risk in 5+ domains | 1: >= 5% | 0: below that
#   consistency     2: I2 < 50% | 1: I2 < 75% | 0: 75% or more
#
# Two ratings, not one, because they answer different questions and the first alone is misleading here.
# Rating A is confidence in the POOLED CV AS A POINT ESTIMATE. Rating B is confidence in the review's actual
# CONCLUSION - that control-group variability is high, heterogeneous, and incompatible with the group sizes in
# common use. A wide prediction interval and a high I2 count AGAINST rating A and FOR rating B: they are the
# finding, not a flaw in it. Scoring a variability review only on rating A would mark down its own result for
# being what it is, which is why both are reported and rating B is the one the conclusions rest on.
#
# Output: data/processed/analysis/confidence_by_stratum.csv
# Run: Rscript analysis/71_confidence.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(tidyr); library(stringr)})
A <- "data/processed/analysis"
cv  <- read_csv(file.path(A, "meta_cv_results.csv"), show_col_types = FALSE) %>%
  filter(analysis == "primary (published numbers)", scenario == "as_reported", !is.na(est))
d   <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(analysis_set == "primary", !is.na(mean_final), !is.na(sd), !is.na(n), n > 1)
rob <- read_csv(file.path(A, "rob_by_study.csv"), show_col_types = FALSE)
d <- d %>% left_join(rob %>% select(study_id, low_risk_study), by = "study_id")

# Which groups belong to which stratum, read back from how 52_meta_cv.R names them.
members <- function(stratum) {
  if (str_starts(stratum, "ALL")) return(d)
  # Two naming schemes come out of 52_meta_cv.R: "unit=<x>" for the unit strata, and
  # "<species> | <unit> | <permanence> | <occlusion>" for the model strata. The first version of this
  # function handled only the first, so the twelve model strata were silently skipped and item 14 covered
  # 8 of the 20 strata - the twelve missing ones being exactly the ones a researcher looks up.
  if (str_detect(stratum, "\\|")) {
    parts <- str_trim(str_split(stratum, "\\|")[[1]])
    if (length(parts) != 4) return(NULL)
    return(d %>% filter(species == parts[1], unit_category == parts[2],
                        permanent_or_transient == parts[3], occlusion_method == parts[4]))
  }
  kv <- str_split_fixed(stratum, "=", 2)
  v <- c(unit = "unit_category", species = "species", occlusion = "occlusion_method",
         method = "infarct_method", sex = "sex")[kv[1]]
  if (is.na(v) || !v %in% names(d)) return(NULL)
  d %>% filter(.data[[v]] == kv[2])
}

score <- function(row) {
  m <- members(row$stratum); if (is.null(m) || !nrow(m)) return(NULL)
  pi_fold <- if (!is.na(row$pi_hi) && !is.na(row$pi_lo) && row$pi_lo > 0) row$pi_hi / row$pi_lo else NA_real_
  pct_indirect <- 100 * mean(m$converted_flag %in% c(1, TRUE, "1") | m$digitized_flag %in% c(1, TRUE, "1"), na.rm = TRUE)
  pct_lowrob <- 100 * mean(tapply(m$low_risk_study, m$study_id, function(x) any(x %in% c(TRUE, "TRUE", 1))), na.rm = TRUE)
  s_size <- if (row$groups >= 50 && row$studies >= 30) 2 else if (row$groups >= 20 && row$studies >= 10) 1 else 0
  s_prec <- if (is.na(pi_fold)) 0 else if (pi_fold < 3) 2 else if (pi_fold < 6) 1 else 0
  s_dir  <- if (is.na(pct_indirect)) 0 else if (pct_indirect < 10) 2 else if (pct_indirect < 40) 1 else 0
  s_rob  <- if (is.na(pct_lowrob)) 0 else if (pct_lowrob >= 20) 2 else if (pct_lowrob >= 5) 1 else 0
  s_cons <- if (is.na(row$i2)) 0 else if (row$i2 < 50) 2 else if (row$i2 < 75) 1 else 0
  tot <- s_size + s_prec + s_dir + s_rob + s_cons
  # Rating B: the evidence that variability is high and heterogeneous. Size and directness still matter, but
  # spread is evidence rather than imprecision, and a conclusion that holds despite poor reporting is stronger
  # rather than weaker - so risk of bias enters only through whether enough studies exist to see the pattern.
  b_size <- s_size
  b_spread <- if (is.na(pi_fold)) 0 else if (pi_fold >= 6) 2 else if (pi_fold >= 3) 1 else 0
  b_het <- if (is.na(row$i2)) 0 else if (row$i2 >= 75) 2 else if (row$i2 >= 50) 1 else 0
  b_dir <- s_dir
  tot_b <- b_size + b_spread + b_het + b_dir
  tibble(stratum = row$stratum, groups = row$groups, studies = row$studies,
         cv = row$est, pi_lo = row$pi_lo, pi_hi = row$pi_hi, pi_fold = pi_fold, i2 = row$i2,
         pct_digitised_or_converted = pct_indirect, pct_studies_low_risk = pct_lowrob,
         s_size, s_precision = s_prec, s_directness = s_dir, s_risk_of_bias = s_rob,
         s_consistency = s_cons, total = tot,
         confidence_point_estimate = case_when(tot >= 8 ~ "high", tot >= 6 ~ "moderate",
                                               tot >= 4 ~ "low", TRUE ~ "very low"),
         total_b = tot_b,
         confidence_conclusion = case_when(tot_b >= 7 ~ "high", tot_b >= 5 ~ "moderate",
                                           tot_b >= 3 ~ "low", TRUE ~ "very low"))
}

res <- bind_rows(lapply(seq_len(nrow(cv)), function(i) score(cv[i, ])))
missed <- setdiff(cv$stratum, res$stratum)
if (length(missed))
  stop("confidence table would silently omit ", length(missed), " strata: ",
       paste(head(missed, 4), collapse = "; "))
write_csv(res, file.path(A, "confidence_by_stratum.csv"))

cat("== confidence in the evidence, by stratum (protocol item 14) ==\n")
res %>% arrange(desc(total), desc(groups)) %>%
  mutate(cv = round(cv, 3), pi = sprintf("%.2f-%.2f", pi_lo, pi_hi), fold = round(pi_fold, 1),
         i2 = round(i2), digit_conv = round(pct_digitised_or_converted), lowrob = round(pct_studies_low_risk, 1)) %>%
  select(stratum, groups, studies, cv, pi, fold, i2, conv = digit_conv, lowrob,
         A = total, conf_estimate = confidence_point_estimate,
         B = total_b, conf_conclusion = confidence_conclusion) %>%
  as.data.frame() %>% print(row.names = FALSE)
cat("\nA = confidence that the pooled CV is near its point estimate.\n")
cat("B = confidence that variability is high and heterogeneous, which is what the review concludes.\n")
cat("\nsummary:\n")
res %>% count(confidence_point_estimate, confidence_conclusion) %>% as.data.frame() %>% print(row.names = FALSE)
cat(sprintf("\nwritten: %s/confidence_by_stratum.csv\n", A))
