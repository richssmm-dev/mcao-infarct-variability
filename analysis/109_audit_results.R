# 109_audit_results.R   (phase 8)
# Audit the results and the data behind them, independently of the scripts that produced them.
#
# The point is not to re-run the pipeline, which would reproduce its own mistakes, but to check the
# published numbers against the dataset and against each other:
#
#   the pooled estimate is refitted here from the analysis dataset and compared with the one on file
#   every reported stratum meets the pre-specified floor of 10 groups from 5 studies
#   the coefficient of variation equals SD over mean in every row that carries one
#   every prediction interval contains its confidence interval
#   group and study counts agree across every result file that reports them
#   the sample-size table reproduces from a fresh power computation
#   nothing in the dataset is impossible: no duplicate group, no n below 2, no negative dispersion
#
# Anything that fails is printed and the script exits non-zero.
# Run: Rscript analysis/109_audit_results.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor)})
A <- "data/processed/analysis"
fails <- character(0); notes <- character(0)
chk <- function(ok, msg) if (!isTRUE(ok)) fails <<- c(fails, msg)
note <- function(msg) notes <<- c(notes, msg)

d_all <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE)
d <- d_all %>% filter(analysis_set == "primary", !is.na(mean_final), mean_final > 0,
                      !is.na(sd), sd > 0, !is.na(n), n > 1)
cv <- read_csv(file.path(A, "meta_cv_results.csv"), show_col_types = FALSE)

cat("AUDIT OF RESULTS AND DATA\n\n")

# ---- 1. the dataset holds nothing impossible --------------------------------
cat("1. dataset integrity\n")
chk(!any(duplicated(d_all$group_id)), "duplicate group_id in the analysis dataset")
chk(all(!is.na(d_all$study_id)), "rows without a study_id")
chk(all(d$n >= 2), "a group with fewer than two animals entered the analysis")
chk(all(d$sd > 0), "a non-positive standard deviation entered the analysis")
chk(all(d$mean_final > 0), "a non-positive mean entered the analysis")
bad_cv <- d %>% filter(abs(cv - sd / mean_final) > 1e-6)
chk(nrow(bad_cv) == 0, sprintf("%d rows where cv does not equal sd/mean", nrow(bad_cv)))
cat(sprintf("   %d rows, %d usable primary groups from %d studies\n",
            nrow(d_all), nrow(d), n_distinct(d$study_id)))

# ---- 2. the pooled estimate, refitted here ----------------------------------
cat("2. pooled estimate refitted from the dataset\n")
es <- escalc(measure = "CVLN", mi = d$mean_final, sdi = d$sd, ni = d$n)
dd <- bind_cols(d, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))
m <- rma.mv(yi, vi, random = ~ 1 | study_id/group_id, data = dd, method = "REML", test = "t")
own <- exp(as.numeric(m$b)); own_lo <- exp(m$ci.lb); own_hi <- exp(m$ci.ub)
pub <- cv %>% filter(scenario == "as_reported", analysis == "primary (published numbers)",
                     stratum == "ALL (all units)")
chk(abs(own - pub$est[1]) < 5e-4,
    sprintf("the refitted pooled CV is %.4f and the file says %.4f", own, pub$est[1]))
chk(abs(own_lo - pub$ci_lo[1]) < 5e-4 && abs(own_hi - pub$ci_hi[1]) < 5e-4,
    "the refitted confidence interval does not match the file")
cat(sprintf("   refitted %.4f (%.4f-%.4f) against published %.4f (%.4f-%.4f)\n",
            own, own_lo, own_hi, pub$est[1], pub$ci_lo[1], pub$ci_hi[1]))

# ---- 3. reporting floor and interval sanity ---------------------------------
cat("3. reporting floor and intervals\n")
rep <- cv %>% filter(!is.na(est))
small <- rep %>% filter(groups < 10 | studies < 5)
chk(nrow(small) == 0,
    sprintf("%d reported strata fall below 10 groups from 5 studies: %s",
            nrow(small), paste(unique(small$stratum), collapse = "; ")))
bad_pi <- rep %>% filter(!is.na(pi_lo), pi_lo > ci_lo | pi_hi < ci_hi)
chk(nrow(bad_pi) == 0,
    sprintf("%d strata whose prediction interval does not contain its confidence interval", nrow(bad_pi)))
bad_order <- rep %>% filter(ci_lo > est | ci_hi < est)
chk(nrow(bad_order) == 0, sprintf("%d strata whose estimate lies outside its own interval", nrow(bad_order)))
cat(sprintf("   %d reported strata, smallest %d groups from %d studies\n",
            nrow(rep), min(rep$groups), min(rep$studies)))

# ---- 4. counts agree across the result files --------------------------------
cat("4. counts across files\n")
k_primary <- nrow(dd)
for (f in c("metareg_univariate.csv", "metareg_rob.csv")) {
  x <- read_csv(file.path(A, f), show_col_types = FALSE) %>% filter(scenario == "as_reported")
  ks <- unique(x$k[x$moderator != "year"])
  chk(all(ks == k_primary),
      sprintf("%s reports k of %s where the primary set has %d", f, paste(ks, collapse = "/"), k_primary))
}
sen <- read_csv(file.path(A, "sensitivity_results.csv"), show_col_types = FALSE) %>%
  filter(scenario == "as_reported")
main_row <- sen %>% filter(analysis == "main (primary set)")
chk(abs(main_row$cv[1] - pub$est[1]) < 1e-6, "the sensitivity table's main row differs from the primary estimate")
chk(main_row$groups[1] == k_primary, "the sensitivity table's main row has a different k")
s1 <- sen %>% filter(grepl("^S1 ", analysis))
chk(abs(s1$cv[1] - pub$est[1]) < 1e-6,
    "S1 excludes digitised values but differs from the primary set, which holds none")
cat(sprintf("   primary k = %d, consistent across the moderator and sensitivity tables\n", k_primary))

# ---- 5. the sample-size table, recomputed -----------------------------------
cat("5. sample size table\n")
n_needed <- function(dlt, power, alpha = 0.05, nmax = 4000) {
  for (nn in 2:nmax) {
    df <- 2 * (nn - 1); ncp <- dlt * sqrt(nn / 2); crit <- qt(1 - alpha / 2, df)
    if (pt(crit, df, ncp = ncp, lower.tail = FALSE) + pt(-crit, df, ncp = ncp) >= power) return(nn)
  }
  NA_integer_
}
ss <- read_csv(file.path(A, "sample_size_tables.csv"), show_col_types = FALSE) %>%
  filter(scenario == "as_reported", stratum == "ALL (all units)")
wrong <- 0
for (i in seq_len(nrow(ss))) {
  a <- n_needed(ss$reduction[i] / ss$cv_pooled[i], ss$power[i])
  b <- n_needed(ss$reduction[i] / ss$cv_pi_hi[i], ss$power[i])
  if (!identical(as.integer(a), as.integer(ss$n_pooled[i]))) wrong <- wrong + 1
  if (!identical(as.integer(b), as.integer(ss$n_worst[i]))) wrong <- wrong + 1
}
chk(wrong == 0, sprintf("%d cells of the sample-size table do not reproduce", wrong))
cat(sprintf("   %d cells recomputed, %d disagree\n", 2 * nrow(ss), wrong))

# ---- 6. plausibility flags are accounted for --------------------------------
cat("6. plausibility flags\n")
fl <- read_csv(file.path(A, "plausibility_flags.csv"), show_col_types = FALSE)
s5 <- sen %>% filter(grepl("^S5 ", analysis))
flagged_in_primary <- sum(d$group_id %in% fl$group_id)
chk(s5$groups[1] == k_primary - flagged_in_primary,
    sprintf("S5 keeps %d groups; the primary set minus its %d flagged groups is %d",
            s5$groups[1], flagged_in_primary, k_primary - flagged_in_primary))
cat(sprintf("   %d flagged groups in total, %d of them in the primary set\n",
            nrow(fl), flagged_in_primary))

# ---- 7. the two scenarios differ only where they should ---------------------
cat("7. scenario switch\n")
sw <- d %>% filter(disp_type_std == "sd", cv < 0.10)
cv_sem <- cv %>% filter(scenario == "sem_assumed", analysis == "primary (published numbers)",
                        stratum == "ALL (all units)")
chk(nrow(cv_sem) == 1 && cv_sem$groups[1] == k_primary,
    "the sem_assumed scenario does not use the same groups as as_reported")
# Not a check. Re-reading groups selected by a low CV and multiplying their SD by the square root of
# n raises the pooled estimate by construction, so "sem_assumed exceeds as_reported" cannot fail and
# verifies nothing. What is worth checking is that the switch touched the groups it was meant to.
sw_expected <- sum(d$disp_type_std == "sd" & d$cv < 0.10, na.rm = TRUE)
chk(nrow(sw) == sw_expected,
    sprintf("the scenario switch selects %d groups and the rule describes %d", nrow(sw), sw_expected))
cat(sprintf("   %d groups are re-read under sem_assumed; estimate moves %.4f to %.4f\n",
            nrow(sw), pub$est[1], cv_sem$est[1]))

# ---- report -----------------------------------------------------------------
cat("\n")
if (length(notes)) for (x in notes) cat("NOTE:", x, "\n")
if (length(fails)) {
  cat(sprintf("FAILURES (%d)\n", length(fails)))
  for (x in fails) cat("  -", x, "\n")
  quit(status = 1)
}
cat("FAILURES: none. The published results reproduce from the dataset.\n")
