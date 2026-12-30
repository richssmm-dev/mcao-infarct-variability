# 101_power_taylor_check.R   (phase 7, post hoc: supports the sample-size section)
# How wrong is the sample-size table, and in which direction?
#
# 54_sample_size.R converts a relative reduction r into d = r / CV, which assumes the two arms share a
# standard deviation. Taylor's law says they do not: the SD scales with the mean, so a treated group whose
# mean fell by r also has a smaller SD, the pooled SD sits below the control's, and the real d is larger
# than r / CV. The table therefore asks for more animals than the design needs. This script measures by how
# much, using the same exact non-central t routine, so the manuscript can state the direction with a number
# instead of a hand wave.
#
# It also prices the opposite error. The CV that feeds the table is a floor (see the five signals), so the
# third block runs the same grid at CV 0.28, the value the better-conducted subsets reach.
#
# Arithmetic over published results, not a new analysis of the data. Nothing here changes any estimate.
# Output: data/processed/analysis/power_taylor_check.csv
# Run: Rscript analysis/101_power_taylor_check.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(tidyr)})
A <- "data/processed/analysis"

n_needed <- function(d, power, alpha = 0.05, nmax = 4000) {
  if (!is.finite(d) || d <= 0) return(NA_integer_)
  for (n in 2:nmax) {
    df <- 2 * (n - 1); ncp <- d * sqrt(n / 2); crit <- qt(1 - alpha / 2, df)
    if (pt(crit, df, ncp = ncp, lower.tail = FALSE) + pt(-crit, df, ncp = ncp) >= power) return(n)
  }
  NA_integer_
}

tl <- read_csv(file.path(A, "taylor_law.csv"), show_col_types = FALSE)
b <- tl %>% filter(if ("stratum" %in% names(.)) stratum == "ALL" else TRUE) %>%
     { if ("slope" %in% names(.)) .$slope[1] else .$est[1] }
cv  <- read_csv(file.path(A, "sample_size_tables.csv"), show_col_types = FALSE) %>%
       filter(scenario == "as_reported", stratum == "ALL (all units)")
cv_pooled <- cv$cv_pooled[1]; cv_hi <- cv$cv_pi_hi[1]
cat(sprintf("Taylor slope b = %.4f; pooled CV %.3f; upper prediction limit %.3f\n\n", b, cv_pooled, cv_hi))

out <- expand_grid(reduction = c(0.20, 0.30, 0.40, 0.50), power = c(0.80, 0.90)) %>%
  mutate(sd_factor   = sqrt((1 + (1 - reduction)^(2 * b)) / 2),
         n_pooled    = mapply(function(r, p) n_needed(r / cv_pooled, p), reduction, power),
         n_pooled_taylor = mapply(function(r, p, f) n_needed(r / (cv_pooled * f), p), reduction, power, sd_factor),
         n_worst     = mapply(function(r, p) n_needed(r / cv_hi, p), reduction, power),
         n_worst_taylor  = mapply(function(r, p, f) n_needed(r / (cv_hi * f), p), reduction, power, sd_factor),
         n_cv028     = mapply(function(r, p) n_needed(r / 0.28, p), reduction, power),
         taylor_slope = b, cv_pooled = cv_pooled, cv_pi_hi = cv_hi)
write_csv(out, file.path(A, "power_taylor_check.csv"))

# The table the published script writes must still be the one it wrote: this script only adds columns.
stopifnot(all(out$n_pooled == cv$n_pooled[match(paste(out$reduction, out$power),
                                                paste(cv$reduction, cv$power))]))
cat("n per group: as published -> with Taylor's law -> at CV 0.28\n")
out %>% mutate(line = sprintf("  %2.0f%% reduction, %2.0f%% power: pooled %3d -> %3d | worst case %3d -> %3d | CV 0.28: %3d",
               100*reduction, 100*power, n_pooled, n_pooled_taylor, n_worst, n_worst_taylor, n_cv028)) %>%
  pull(line) %>% cat(sep = "\n")
cat(sprintf("\n\nwrote %s\n", file.path(A, "power_taylor_check.csv")))
