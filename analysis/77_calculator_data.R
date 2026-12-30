# 77_calculator_data.R   (phase 7)
# Exports everything the sample-size calculator needs as a JavaScript file, so the tool carries the numbers
# the analysis produced rather than numbers retyped by hand. Written as `const ESTIMATES = {...}` rather than
# JSON because the calculator must work from a local file, and a browser blocks fetch() on file:// URLs - the
# tool has to run offline from the Zenodo deposit, not only from a web server.
#
# What goes in, and why each piece is needed for an honest answer:
#   cv        the pooled coefficient of variation for the stratum
#   pi_lo/hi  its prediction interval - the range a NEW study should expect, which is what a power
#             calculation actually needs; the pooled value alone understates the risk badly here
#   scenarios both as_reported and sem_assumed, because ambiguous SD/SEM labelling is this review's largest
#             single source of uncertainty and the user should see its effect
#   rob_ratio the CV ratio for studies at low risk of bias, so the tool can say that the pooled estimate is a
#             floor: better-conducted studies report MORE variability, not less
#
# Output: calculator/estimates.js
# Run: Rscript analysis/77_calculator_data.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(jsonlite); library(stringr)})
A <- "data/processed/analysis"; OUT <- "calculator"; dir.create(OUT, showWarnings = FALSE)

cv <- read_csv(file.path(A, "meta_cv_results.csv"), show_col_types = FALSE) %>%
  filter(analysis == "primary (published numbers)", !is.na(est))

strata <- cv %>%
  transmute(stratum, scenario, groups, studies, cv = est, ci_lo, ci_hi, pi_lo, pi_hi, i2) %>%
  mutate(kind = case_when(str_starts(stratum, "ALL") ~ "overall",
                          str_starts(stratum, "unit=") ~ "unit",
                          TRUE ~ "model"),
         # the model strata are named "species | unit | permanence | occlusion"
         species = ifelse(kind == "model", str_trim(str_split_fixed(stratum, "\\|", 4)[, 1]), NA),
         unit    = case_when(kind == "unit" ~ sub("^unit=", "", stratum),
                             kind == "model" ~ str_trim(str_split_fixed(stratum, "\\|", 4)[, 2]),
                             TRUE ~ NA_character_),
         permanence = ifelse(kind == "model", str_trim(str_split_fixed(stratum, "\\|", 4)[, 3]), NA),
         occlusion  = ifelse(kind == "model", str_trim(str_split_fixed(stratum, "\\|", 4)[, 4]), NA))

# How much higher the better-conducted studies report. This is what lets the tool warn that the pooled CV is
# a floor rather than a best guess.
rob <- read_csv(file.path(A, "metareg_rob.csv"), show_col_types = FALSE) %>%
  filter(scenario == "as_reported", moderator == "n_low_risk_domains", term != "intrcpt")
blind <- read_csv(file.path(A, "metareg_rob.csv"), show_col_types = FALSE) %>%
  filter(scenario == "as_reported", moderator == "syrcle_blinding_outcome_assessment", term == ".xlow")
complete <- read_csv(file.path(A, "metareg_rob.csv"), show_col_types = FALSE) %>%
  filter(scenario == "as_reported", moderator == "syrcle_incomplete_outcome_data", term == ".xlow")

taylor <- read_csv(file.path(A, "taylor_law.csv"), show_col_types = FALSE) %>%
  filter(scenario == "as_reported", subset == "ALL units")

# Attrition, for the calculator's "allocate" figure. Researchers need to know how many animals to START with,
# and the analysed n is what every power calculation returns. The honest rate is hard to pin down: of the 548
# control groups reporting both an allocated and an analysed n, two thirds report losing nobody, which is not
# credible for this model and is almost certainly under-reporting rather than perfect surgery. The default
# therefore comes from the 42 groups that explicitly counted deaths AND exclusions - studies that actually did
# the arithmetic - and the spread is carried so the user can move it.
ad <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(analysis_set == "primary", !is.na(n), n > 1) %>%
  mutate(alloc = suppressWarnings(as.numeric(n_allocated)),
         mort = suppressWarnings(as.numeric(mortality_n)),
         excl = suppressWarnings(as.numeric(excluded_n)))
counted <- ad %>% filter(!is.na(alloc), alloc > 0, !is.na(mort), !is.na(excl), (mort + excl) <= alloc) %>%
  mutate(loss = (mort + excl) / alloc)
implied <- ad %>% filter(!is.na(alloc), alloc >= n, alloc > 0) %>% mutate(loss = 1 - n / alloc)
attr_info <- list(
  groups_counted = nrow(counted), studies_counted = n_distinct(counted$study_id),
  loss_median = round(median(counted$loss), 3),
  loss_p25 = round(quantile(counted$loss, .25)[[1]], 3),
  loss_p75 = round(quantile(counted$loss, .75)[[1]], 3),
  pct_reporting_zero_of_counted = round(100 * mean(counted$loss == 0), 1),
  groups_alloc_vs_analysed = nrow(implied),
  pct_reporting_zero_overall = round(100 * mean(implied$loss == 0), 1))
cat(sprintf("attrition: %d groups counted deaths and exclusions; median loss %.1f%% (IQR %.1f-%.1f)\n",
            attr_info$groups_counted, 100 * attr_info$loss_median,
            100 * attr_info$loss_p25, 100 * attr_info$loss_p75))
cat(sprintf("  %.0f%% of the %d groups reporting allocated and analysed report losing nobody\n",
            attr_info$pct_reporting_zero_overall, attr_info$groups_alloc_vs_analysed))

meta <- list(
  generated = as.character(Sys.Date()),
  n_groups = max(cv$groups[str_starts(cv$stratum, "ALL")]),
  n_studies = max(cv$studies[str_starts(cv$stratum, "ALL")]),
  rob_per_low_domain = round(rob$ratio[1], 3),
  rob_blinded_outcome = round(blind$ratio[1], 3),
  rob_complete_data = round(complete$ratio[1], 3),
  taylor_slope = round(taylor$slope[1], 3),
  taylor_ci = c(round(taylor$ci_lo[1], 3), round(taylor$ci_hi[1], 3)),
  attrition = attr_info)

# The power calculation is precomputed here rather than reimplemented in JavaScript: the non-central t is
# awkward to get right in a browser, and a precomputed answer cannot disagree with the paper's own tables.
#
# A grid over CV would be the obvious way, and it is wrong: rounding the CV to the nearest grid point moved
# three of the eight headline sample sizes by one animal. Exported instead is the minimum detectable effect
# size d for each group size n - the d at which power reaches the target. That quantity does not depend on
# the reduction being sought, so a vector of 499 numbers per power level answers every (CV, reduction) pair
# exactly: a study needs the smallest n whose d_min is at or below reduction / CV.
d_min_for_n <- function(k, power, alpha = 0.05) {
  df <- 2 * (k - 1); crit <- qt(1 - alpha / 2, df)
  pw <- function(d) { ncp <- d * sqrt(k / 2)
    pt(crit, df, ncp = ncp, lower.tail = FALSE) + pt(-crit, df, ncp = ncp) }
  if (pw(50) < power) return(NA_real_)
  uniroot(function(d) pw(d) - power, c(1e-6, 50), tol = 1e-9)$root
}
NMAX <- 500L
pw_grid <- c(0.80, 0.90)
dmin <- lapply(pw_grid, function(pw) vapply(2:NMAX, d_min_for_n, numeric(1), power = pw))
cat(sprintf("minimum detectable effect size exported for n = 2 to %d at %s power\n",
            NMAX, paste0(100 * pw_grid, "%", collapse = " and ")))
cat(sprintf("  at 80%% power: n=2 needs d=%.2f, n=10 needs d=%.2f, n=100 needs d=%.2f\n",
            dmin[[1]][1], dmin[[1]][9], dmin[[1]][99]))

# Checked against the tables the paper reports, so a disagreement cannot ship unnoticed.
ss <- read_csv(file.path(A, "sample_size_tables.csv"), show_col_types = FALSE) %>%
  filter(scenario == "as_reported", str_starts(stratum, "ALL"))
n_from_dmin <- function(cv, reduction, power) {
  v <- dmin[[which(abs(pw_grid - power) < 1e-9)]]
  i <- which(v <= reduction / cv)[1]
  if (is.na(i)) NA_integer_ else i + 1L
}
chk <- ss %>% rowwise() %>%
  mutate(calc_pooled = n_from_dmin(cv_pooled, reduction, power),
         calc_worst  = n_from_dmin(cv_pi_hi, reduction, power)) %>% ungroup()
bad <- chk %>% filter(calc_pooled != n_pooled | calc_worst != n_worst)
if (nrow(bad)) { print(as.data.frame(bad)); stop("the calculator would disagree with the paper's own tables") }
cat(sprintf("  verified against all %d rows of sample_size_tables.csv for the overall stratum\n", nrow(chk)))

lut <- list(power = pw_grid, n_min = 2L, n_max = NMAX, d_min = dmin)

js <- paste0(
  "// Generated by analysis/77_calculator_data.R on ", Sys.Date(), ". Do not edit by hand:\n",
  "// every number here comes from the review's own result tables.\n",
  "const ESTIMATES = ", toJSON(list(meta = meta, strata = strata, lut = lut),
                               auto_unbox = TRUE, digits = 6, na = "null"),
  ";\n")
writeLines(js, file.path(OUT, "estimates.js"))

cat(sprintf("%d stratum-scenario rows exported (%d strata x 2 scenarios)\n",
            nrow(strata), n_distinct(strata$stratum)))
cat(sprintf("overall: %d groups from %d studies\n", meta$n_groups, meta$n_studies))
cat(sprintf("risk of bias: %.3f per low-risk domain, %.3f blinded outcome, %.3f complete data\n",
            meta$rob_per_low_domain, meta$rob_blinded_outcome, meta$rob_complete_data))
cat(sprintf("Taylor slope: %.3f (%.3f-%.3f)\n", meta$taylor_slope, meta$taylor_ci[1], meta$taylor_ci[2]))
cat(sprintf("written: %s/estimates.js\n", OUT))
