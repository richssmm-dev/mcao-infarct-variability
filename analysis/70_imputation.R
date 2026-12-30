# 70_imputation.R   (phase 6, protocol item 12.5, sensitivity)
# Multiple imputation of the missing moderators, as a sensitivity analysis against the main approach, which
# gives missingness its own category ("not_reported"). The two answer different questions and the contrast is
# the point:
#
#   "not_reported" as a category asks: do studies that DON'T REPORT a feature differ in variability? That is a
#   question about reporting, and this review has already shown it has a real answer (studies silent about
#   attrition report a 21% lower CV).
#
#   Imputation asks: if we knew the missing values, what would the moderator's effect be? It assumes the data
#   are missing at random given everything else in the model - which, in a literature where silence correlates
#   with conduct, is a strong and probably wrong assumption. It is therefore the sensitivity analysis and not
#   the primary one, and a difference between the two is evidence about reporting rather than about biology.
#
# Pooling follows Rubin's rules on the log scale, where the CV ratio is approximately normal.
#
# Output: data/processed/analysis/imputation_sensitivity.csv
# Run: Rscript analysis/70_imputation.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor); library(mice); library(tidyr)})
A <- "data/processed/analysis"; set.seed(20261224)
d0 <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(analysis_set == "primary", !is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1) %>%
  left_join(read_csv("data/processed/extraction/final_articles.csv", show_col_types = FALSE) %>%
              select(study_id = screen_id, year = study_year), by = "study_id") %>%
  mutate(year = suppressWarnings(as.numeric(year)))

es <- escalc(measure = "CVLN", mi = d0$mean_final, sdi = d0$sd, ni = d0$n)
d <- bind_cols(d0, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))

# Variables entering the imputation model. Missingness is real here: duration, anaesthetic class, edema
# correction and year are each unreported in a sizeable share of groups.
imp_vars <- d %>% transmute(
  yi, vi_sqrt = sqrt(vi), n = as.numeric(n), year,
  duration = suppressWarnings(as.numeric(occlusion_duration_min)),
  species = factor(species),
  anaesth = factor(na_if(anaesthetic_class, "not_reported")),
  edema   = factor(na_if(edema_correction_h, "not_reported")),
  unit    = factor(unit_category),
  method  = factor(infarct_method))
cat("missing per variable, as a share of the 611 groups:\n")
print(round(100 * colMeans(is.na(imp_vars)), 1))

M <- 20
mi <- mice(imp_vars, m = M, printFlag = FALSE, seed = 20261224)

band <- function(x) cut(x, c(-Inf, 45, 60, 90, Inf), labels = c("<=45", "60", "90", ">90"))
run <- function(form, keep) {
  bs <- list(); ses <- list()
  for (i in seq_len(M)) {
    ci <- complete(mi, i) %>% mutate(duration_band = relevel(band(duration), ref = "60"),
                                     study_id = d$study_id, group_id = d$group_id, vi = d$vi)
    m <- try(rma.mv(as.formula(paste("yi ~", form)), vi, random = ~ 1 | study_id/group_id,
                    data = ci, test = "t"), silent = TRUE)
    if (inherits(m, "try-error")) next
    nm <- rownames(m$beta); sel <- grep(keep, nm)
    if (!length(sel)) next
    bs[[length(bs) + 1]] <- setNames(as.numeric(m$beta)[sel], nm[sel])
    ses[[length(ses) + 1]] <- setNames(m$se[sel], nm[sel])
  }
  if (!length(bs)) return(NULL)
  terms <- names(bs[[1]]); mm <- length(bs)
  out <- lapply(terms, function(t) {
    b <- vapply(bs, function(x) x[[t]], numeric(1)); s <- vapply(ses, function(x) x[[t]], numeric(1))
    qbar <- mean(b); ubar <- mean(s^2); B <- var(b)            # Rubin's rules
    tot <- ubar + (1 + 1 / mm) * B
    df <- (mm - 1) * (1 + ubar / ((1 + 1 / mm) * B))^2
    tibble(term = t, ratio = exp(qbar), ci_lo = exp(qbar - qt(.975, df) * sqrt(tot)),
           ci_hi = exp(qbar + qt(.975, df) * sqrt(tot)),
           p = 2 * pt(-abs(qbar / sqrt(tot)), df), imputations = mm,
           fmi = round((1 + 1 / mm) * B / tot, 3))
  })
  bind_rows(out)
}

res <- bind_rows(
  run("duration_band", "duration_band") %>% mutate(moderator = "duration"),
  run("anaesth", "anaesth") %>% mutate(moderator = "anaesthetic_class"),
  run("edema", "edema") %>% mutate(moderator = "edema_correction")) %>%
  mutate(analysis = "multiple imputation") %>% relocate(moderator, analysis)
write_csv(res, file.path(A, "imputation_sensitivity.csv"))

cat("\n== after multiple imputation (20 imputations, Rubin's rules) ==\n")
res %>% mutate(across(c(ratio, ci_lo, ci_hi), ~ round(.x, 3)), p = signif(p, 2)) %>%
  as.data.frame() %>% print(row.names = FALSE)
cat("\n'fmi' is the fraction of information missing for that term: high values mean the estimate rests\n",
    "largely on the imputation model rather than on observed data.\n")
cat("\nFor comparison, the primary analysis (missingness as its own category) is in metareg_univariate.csv.\n")
cat(sprintf("written: %s/imputation_sensitivity.csv\n", A))
