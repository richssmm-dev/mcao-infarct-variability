# 68_trend_shape.R   (phase 6, protocol items 12.5 and 12.8)
# Two questions about the shape of a continuous relationship, neither answerable from a single slope.
#
# 1. Is the fall in variability over time linear? A restricted cubic spline on year is compared with the
#    linear fit by AICc and by a likelihood ratio test. (55_secondary_outcomes.R attempted this with an
#    assignment inside the model formula, which is not valid R; the call failed inside try() and printed
#    nothing, so the comparison was never actually made.)
#
# 2. Taylor's law: does the SD scale proportionally with the mean? This is the protocol's complementary
#    analysis of lnSD against ln(mean), and it tests the premise of the whole review. The CV is only a
#    scale-free summary if SD grows in proportion to the mean, that is if the slope is 1. A slope below 1
#    means larger infarcts carry systematically smaller CV, so part of any difference in CV between strata
#    is just a difference in their mean infarct size rather than in their reproducibility.
#
# Output: data/processed/analysis/trend_shape.csv, taylor_law.csv
# Run: Rscript analysis/68_trend_shape.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor); library(splines); library(tidyr)})
A <- "data/processed/analysis"
d0 <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(analysis_set == "primary", !is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1)
# Publication year lives in the article table, not the group table.
d0 <- d0 %>% left_join(read_csv("data/processed/extraction/final_articles.csv", show_col_types = FALSE) %>%
                         select(study_id = screen_id, year = study_year), by = "study_id") %>%
  mutate(year = suppressWarnings(as.numeric(year)))
prep <- function(dat, scen) { if (scen == "sem_assumed") {
  i <- which(dat$disp_type == "sd" & dat$cv < 0.10); dat$sd[i] <- dat$sd[i] * sqrt(dat$n[i]) }; dat }

# ---- 1. shape of the time trend -------------------------------------------
shape <- list()
for (scen in c("as_reported", "sem_assumed")) {
  d <- prep(d0, scen)
  es <- escalc(measure = "CVLN", mi = d$mean_final, sdi = d$sd, ni = d$n)
  dy <- bind_cols(d, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi), !is.na(year))
  kn <- as.numeric(quantile(dy$year, c(.10, .50, .90), na.rm = TRUE))
  lin <- rma.mv(yi ~ I(year - 2010), vi, random = ~ 1 | study_id/group_id, data = dy, test = "t", method = "ML")
  B <- ns(dy$year, knots = kn[2], Boundary.knots = kn[c(1, 3)])
  colnames(B) <- paste0("sp", seq_len(ncol(B)))
  dsp <- bind_cols(dy, as_tibble(B))
  spl <- try(rma.mv(as.formula(paste("yi ~", paste(colnames(B), collapse = " + "))), vi,
                    random = ~ 1 | study_id/group_id, data = dsp, test = "t", method = "ML"), silent = TRUE)
  if (inherits(spl, "try-error")) { cat("spline failed:", as.character(spl), "\n"); next }
  lrt <- max(0, 2 * (logLik(spl)[1] - logLik(lin)[1])); dfd <- spl$p - lin$p
  shape[[length(shape) + 1]] <- tibble(scenario = scen, k = lin$k, studies = n_distinct(dy$study_id),
    knots = paste(round(kn, 0), collapse = ", "),
    linear_ratio_per_year = exp(lin$b[2]), linear_p = lin$pval[2],
    aicc_linear = as.numeric(fitstats(lin))[5], aicc_spline = as.numeric(fitstats(spl))[5],
    lrt_chisq = lrt, lrt_df = dfd, lrt_p = if (dfd > 0) pchisq(lrt, dfd, lower.tail = FALSE) else NA_real_)
}
shape <- bind_rows(shape); write_csv(shape, file.path(A, "trend_shape.csv"))
cat("== 12.8 is the fall in variability linear in time? ==\n")
shape %>% mutate(across(where(is.numeric), ~ signif(.x, 4))) %>% as.data.frame() %>% print(row.names = FALSE)
cat(if (all(shape$aicc_linear <= shape$aicc_spline, na.rm = TRUE))
      "  -> the linear fit is not improved on; report the constant annual ratio.\n" else
      "  -> the spline fits better; the annual ratio is not constant and the curve should be shown.\n")

# ---- 2. Taylor's law --------------------------------------------------------
tay <- list()
for (scen in c("as_reported", "sem_assumed")) {
  d <- prep(d0, scen) %>% mutate(ln_mean = log(mean_final))
  es <- escalc(measure = "SDLN", mi = d$mean_final, sdi = d$sd, ni = d$n)
  dd <- bind_cols(d, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi), is.finite(ln_mean))
  overall <- rma.mv(yi ~ ln_mean, vi, random = ~ 1 | study_id/group_id, data = dd, test = "t")
  sub <- list(`ALL units` = dd)
  for (u in sort(unique(na.omit(dd$unit_category)))) sub[[paste0("unit=", u)]] <- dd %>% filter(unit_category == u)
  for (nm in names(sub)) {
    s <- sub[[nm]]
    if (nrow(s) < 30 || n_distinct(s$study_id) < 10) next
    m <- try(rma.mv(yi ~ ln_mean, vi, random = ~ 1 | study_id/group_id, data = s, test = "t"), silent = TRUE)
    if (inherits(m, "try-error")) next
    # Wald test of the null that matters: slope = 1, i.e. the CV is genuinely scale-free
    z <- (m$b[2] - 1) / m$se[2]
    tay[[length(tay) + 1]] <- tibble(scenario = scen, subset = nm, groups = m$k,
      studies = n_distinct(s$study_id), slope = m$b[2], ci_lo = m$ci.lb[2], ci_hi = m$ci.ub[2],
      p_vs_zero = m$pval[2], p_vs_one = 2 * pt(-abs(z), df = max(m$ddf[2], 1)))
  }
}
tay <- bind_rows(tay); write_csv(tay, file.path(A, "taylor_law.csv"))
cat("\n== 12.5 Taylor's law: ln(SD) on ln(mean). Slope 1 means the CV is scale-free ==\n")
tay %>% mutate(across(c(slope, ci_lo, ci_hi), ~ round(.x, 3)),
               across(c(p_vs_zero, p_vs_one), ~ signif(.x, 3))) %>% as.data.frame() %>% print(row.names = FALSE)
cat(sprintf("\nwritten: %s/trend_shape.csv and taylor_law.csv\n", A))
