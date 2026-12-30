# 62_figures.R
# Every figure for the review, in R with ggplot2 (PI's instruction, 2026-12-24). The script only READS the result
# CSVs in data/processed/analysis/ - it never refits a model - so what a figure shows is what the analysis
# produced. Derived quantities come from 61_figure_data.R.
# Output: figures/F<nn>_<name>.png and .pdf
# Run: Rscript analysis/62_figures.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(ggplot2); library(tidyr)
                                library(scales); library(patchwork); library(stringr)})
A <- "data/processed/analysis"
# Journals put the title, the one-line explanation and the source note in the legend, not inside the
# image, and a figure that carries both repeats itself in print. Run with FIG_BARE=1 to write the same
# figures without that furniture into figures/submission/; the annotated set stays where it is, because
# it is the one that is useful in a talk or in a working review.
BARE <- identical(Sys.getenv("FIG_BARE"), "1")
OUT  <- if (BARE) file.path("figures", "submission") else "figures"
dir.create(OUT, showWarnings = FALSE, recursive = TRUE)
# Three panels scatter their points with geom_jitter, which draws from the RNG, so without a seed the same
# data produced a different image on every run. Found on 2026-12-29, when relabelling a duration band
# changed four PNGs and only two of them had anything to do with the band.
set.seed(20261229)
theme_set(theme_minimal(base_size = 11) +
          theme(panel.grid.minor = element_blank(),
                plot.title = element_text(face = "bold", size = 12),
                plot.subtitle = element_text(colour = "grey30", size = 9),
                plot.caption = element_text(colour = "grey45", size = 8, hjust = 0)))
ACC <- "#2c6fbb"; WARN <- "#c0392b"; MUT <- "grey55"
# The unit categories are stored under the identifiers the pipeline uses. Figures carry the reader's
# names, and they must be the same names in every figure, so the map lives here and nowhere else.
UNIT_LAB <- c("mm3"                   = "Infarct in mm\u00b3",
              "pct_hemisphere_contra" = "% of contralateral hemisphere",
              "pct_hemisphere_ipsi"   = "% of ipsilateral hemisphere",
              "pct_brain"             = "% of whole brain",
              "pct_unspecified"       = "%, denominator not stated",
              "area_slice"            = "Area per slice",
              "other"                 = "Other units")
unit_lab <- function(x) ifelse(is.na(UNIT_LAB[x]), x, UNIT_LAB[x])
# Every plot is kept so 110_composite_figures.R can assemble the multi-panel figures from the same
# objects the single-panel files are drawn from. Rebuilding the panels in a second script would let
# the two drift apart, which is exactly the kind of divergence this project keeps finding.
PLOTS <- list()
save_fig <- function(p, name, w = 8, h = 5.5) {
  PLOTS[[name]] <<- p
  if (BARE) {
    p <- if (inherits(p, "patchwork")) {
      (p & labs(title = NULL, subtitle = NULL, caption = NULL)) +
        patchwork::plot_annotation(title = NULL, subtitle = NULL, caption = NULL)
    } else p + labs(title = NULL, subtitle = NULL, caption = NULL)
  }
  ggsave(file.path(OUT, paste0(name, ".png")), p, width = w, height = h, dpi = 200, bg = "white")
  ggsave(file.path(OUT, paste0(name, ".pdf")), p, width = w, height = h, device = cairo_pdf, bg = "white")
  cat("  ", name, "\n")
}
rd <- function(f) { p <- file.path(A, f)
  if (!file.exists(p)) { warning("MISSING INPUT, figure skipped: ", p, call. = FALSE); return(NULL) }
  read_csv(p, show_col_types = FALSE) }

dset <- rd("analysis_dataset.csv") %>% filter(!is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1)
prim <- dset %>% filter(analysis_set == "primary")
cv   <- rd("meta_cv_results.csv")
cat("writing figures\n")

# ---- F01 PRISMA flow is drawn by 76_prisma_figure.R, which needs its own layout logic -------------

# ---- F02 pooled CV by stratum, with prediction interval -------------------
s <- cv %>% filter(analysis == "primary (published numbers)", scenario == "as_reported",
                   grepl("^ALL|^unit=", stratum)) %>%
  mutate(stratum = sub("^unit=", "", stratum),
         stratum = ifelse(stratum == "ALL (all units)", "All units", unit_lab(stratum)),
         stratum = reorder(stratum, est))
p <- ggplot(s, aes(est, stratum)) +
  geom_linerange(aes(xmin = pi_lo, xmax = pi_hi), linewidth = 5, colour = alpha(ACC, .18)) +
  geom_linerange(aes(xmin = ci_lo, xmax = ci_hi), linewidth = 1.6, colour = ACC) +
  geom_point(size = 2.6, colour = ACC) +
  geom_text(aes(x = pi_hi, label = sprintf("%d groups / %d studies", groups, studies)),
            hjust = -0.08, size = 2.9, colour = MUT) +
  scale_x_continuous("Coefficient of variation of control-group infarct volume",
                     breaks = seq(0, 1.2, .2),   # the default left 0 and 20% unlabelled, where the estimates sit
                     labels = percent_format(accuracy = 1), expand = expansion(mult = c(.02, .35))) +
  labs(y = NULL, title = "Pooled variability, and the range a new study should expect",
       subtitle = "Dark bar: 95% confidence interval for the pooled CV. Pale bar: 95% prediction interval.",
       caption = "The prediction interval, not the pooled estimate, is what a power calculation for a new experiment needs.")
save_fig(p, "F02_cv_by_stratum", 8.5, 4.5)

# ---- F03 distribution of the CV across control groups ---------------------
med <- median(prim$cv, na.rm = TRUE)
p <- ggplot(prim, aes(cv)) +
  geom_histogram(bins = 45, fill = alpha(ACC, .75), colour = "white", linewidth = .2) +
  geom_vline(xintercept = med, colour = WARN, linetype = 2) +
  annotate("text", x = med, y = Inf, label = sprintf("  median %.2f", med), hjust = 0, vjust = 1.6, colour = WARN, size = 3.2) +
  # limits = c(0, 1.2) used to cut four groups off the right, between CV 1.26 and 1.66, without saying
  # so. They are the most variable control groups in the review, which is what this figure is about.
  scale_x_continuous("Coefficient of variation", labels = percent_format(accuracy = 1),
                     breaks = seq(0, 1.75, .25)) +
  labs(y = "Control groups", title = "Variability differs enormously between control groups",
       subtitle = sprintf("%s control groups from %s studies, values published as numbers",
                          comma(nrow(prim)), comma(n_distinct(prim$study_id))),
       caption = "No model is involved: this is the raw spread that the prediction interval in Figure 2 summarises.")
save_fig(p, "F03_cv_distribution", 7.5, 4.5)

# ---- F04 sample size needed, against the observed CV ----------------------
ss <- rd("sample_size_tables.csv")
grid <- tibble(cv = seq(0.08, 0.80, by = 0.005)) %>%
  cross_join(tibble(reduction = c(0.20, 0.30, 0.50))) %>%
  rowwise() %>% mutate(n = {
    d <- reduction / cv; v <- NA_integer_
    for (k in 2:400) { df <- 2 * (k - 1); ncp <- d * sqrt(k / 2); cr <- qt(.975, df)
      if (pt(cr, df, ncp = ncp, lower.tail = FALSE) + pt(-cr, df, ncp = ncp) >= .8) { v <- k; break } }
    v }) %>% ungroup() %>% mutate(reduction = factor(percent(reduction, accuracy = 1)))
p <- ggplot() +
  geom_density(data = prim, aes(cv, after_stat(scaled) * 90), fill = "grey88", colour = NA) +
  geom_line(data = grid, aes(cv, n, colour = reduction), linewidth = .9) +
  annotate("rect", xmin = -Inf, xmax = Inf, ymin = 8, ymax = 12, alpha = .12, fill = WARN) +
  annotate("text", x = .78, y = 10, label = "group sizes in common use (8-12)", hjust = 1, vjust = -0.6, size = 3, colour = WARN) +
  # The grey density must be the distribution of all 611 observed CVs. Under scale limits it was computed
  # on the 529 inside the window and renormalised, so both its shape and its peak were wrong. Zoom only.
  scale_x_continuous("Coefficient of variation of the control group", labels = percent_format(accuracy = 1)) +
  scale_y_continuous("Animals per group for 80% power", expand = expansion(mult = c(0, .02))) +
  coord_cartesian(xlim = c(.08, .8), ylim = c(0, 100)) +
  scale_colour_manual("Reduction to detect", values = c(WARN, ACC, "#117a65")) +
  labs(title = "What the observed variability implies for sample size",
       subtitle = "Grey: distribution of the CV actually observed across control groups",
       caption = "Two-sample t test, alpha 0.05 two-sided, exact non-central t. Equal group sizes assumed.")
save_fig(p, "F04_sample_size", 8, 5)

# ---- F05 CV by occlusion duration -----------------------------------------
db <- prim %>% mutate(band = case_when(is.na(occlusion_duration_min) ~ "not reported",
                                       occlusion_duration_min <= 45 ~ "\u226445 min",
                                       occlusion_duration_min <= 60 ~ "60 min",
                                       occlusion_duration_min <= 90 ~ "90 min", TRUE ~ ">90 min"),
                      band = factor(band, c("\u226445 min", "60 min", "90 min", ">90 min", "not reported")))
p <- ggplot(db, aes(band, cv)) +
  geom_boxplot(outlier.shape = NA, fill = alpha(ACC, .15), colour = ACC, width = .55) +
  geom_jitter(width = .16, alpha = .2, size = .8, colour = "grey30") +
  stat_summary(fun = median, geom = "text", aes(label = sprintf("%.2f", after_stat(y))), vjust = -1.4, size = 3.1, colour = WARN) +
  # coord_cartesian, not scale_y_continuous(limits), so the zoom hides points without removing them.
  # With the scale limit the boxplot and the printed medians were computed on the truncated sample, and
  # two of the five medians printed one hundredth low.
  scale_y_continuous("Coefficient of variation", labels = percent_format(accuracy = 1)) +
  coord_cartesian(ylim = c(0, 1)) +
  # The axis stops at 100% so the boxes stay readable, which hides a few groups. Saying how many, inside
  # the panel, because a reader should not have to take the axis on trust.
  annotate("text", x = Inf, y = Inf, hjust = 1.04, vjust = 1.6, size = 2.9, colour = "grey45",
           label = sprintf("%d groups above 100%% not shown (largest %.2f)",
                           sum(db$cv > 1, na.rm = TRUE), max(db$cv, na.rm = TRUE))) +
  labs(x = "Occlusion duration", title = "Short occlusions are the most variable",
       subtitle = "Brief occlusions sit on the steep part of the damage curve, so small differences in surgery produce large differences in infarct",
       caption = "Boxes: median and interquartile range. Points: individual control groups.")
save_fig(p, "F05_cv_by_duration", 8, 5)

# ---- F06 time: variability and reporting ----------------------------------
yr <- prim %>% left_join(read_csv("data/processed/extraction/final_articles.csv", show_col_types = FALSE) %>%
                           select(study_id = screen_id, year = study_year), by = "study_id") %>%
  filter(!is.na(year), year >= 1995, year <= 2026)
p1 <- ggplot(yr, aes(year, cv)) +
  geom_jitter(width = .25, alpha = .18, size = .8, colour = "grey30") +
  geom_smooth(method = "lm", formula = y ~ x, colour = ACC, fill = alpha(ACC, .2), linewidth = .9) +
  # coord_cartesian, not scale_y_continuous(limits), so the zoom hides points without removing them.
  # With the scale limit the boxplot and the printed medians were computed on the truncated sample, and
  # two of the five medians printed one hundredth low.
  scale_y_continuous("Coefficient of variation", labels = percent_format(accuracy = 1)) +
  coord_cartesian(ylim = c(0, 1)) +
  labs(x = NULL, title = "Variability has fallen; reporting has improved from a very low base",
       subtitle = local({
         tr <- read_csv(file.path(A, "secondary_time_trend.csv"), show_col_types = FALSE)
         sprintf(paste("Each point is a control group; the line is an ordinary least-squares fit for display",
                       "(the model estimate is a %.1f%% fall per year)"), 100 * (1 - tr$ratio[1])) }))
rt <- rd("secondary_reporting_trend.csv")
art <- read_csv("data/processed/extraction/final_articles.csv", show_col_types = FALSE)
# From the harmonised rigour table, so "yes (randomly divided into three groups)" counts as randomisation.
rg <- read_csv("data/processed/extraction/final_articles_rigour.csv", show_col_types = FALSE) %>%
  filter(ft_decision == "include")
items <- c(study_randomization_h = "randomisation", blinded_infarct = "blinded infarct measurement",
           study_arrive_compliance_statement_h = "ARRIVE statement", study_blinded_surgery_h = "blinded surgery",
           study_sample_size_calculation_reported_h = "sample-size calculation",
           study_allocation_concealment_h = "allocation concealment")
rep_long <- lapply(names(items), function(v) rg %>% filter(!is.na(year), year >= 1995) %>%
                     transmute(year = year, item = items[[v]],
                               rep = as.integer(.data[[v]] == "yes"))) %>%
  bind_rows() %>% group_by(item, year) %>% summarise(pct = 100 * mean(rep), n = n(), .groups = "drop") %>% filter(n >= 5)
p2 <- ggplot(rep_long, aes(year, pct, colour = item)) +
  geom_line(linewidth = .8) +
  scale_y_continuous("% of studies reporting", limits = c(0, 100)) +
  scale_colour_brewer(NULL, palette = "Dark2") +
  labs(x = "Year of publication",
       caption = "Reporting of an item is counted only when the study states it; 'not described' never counts as done.")
p <- p1 / p2 + plot_layout(heights = c(1, 1))
save_fig(p, "F06_time_trend", 8.5, 8)

# ---- F07 funnel of the lnCV ----------------------------------------------
fp <- prim %>% mutate(lncv = log(cv), prec = 1 / sqrt(n - 1)) %>% filter(is.finite(lncv))
p <- ggplot(fp, aes(lncv, prec)) +
  geom_point(alpha = .3, size = 1, colour = "grey25") +
  geom_smooth(method = "lm", formula = y ~ x, colour = WARN, se = FALSE, linewidth = .8) +
  scale_y_reverse("Imprecision  1 / sqrt(n - 1)") +
  scale_x_continuous("ln(coefficient of variation)") +
  labs(title = "Small-study effects in the reported variability",
       subtitle = local({
         eg <- read_csv(file.path(A, "secondary_small_study.csv"), show_col_types = FALSE) %>%
           filter(term == "prec")
         sprintf("Smaller control groups report lower variability (Egger slope %.2f, p = %.3g)",
                 eg$est[1], eg$p[1]) }),
       caption = "Classical publication bias does not apply to control groups; this asymmetry points to selective reporting or unreported attrition.")
save_fig(p, "F07_funnel_cv", 7.5, 5)

# ---- F08 risk of bias ------------------------------------------------------
rb <- rd("rob_summary.csv")
if (!is.null(rb)) {
  rl <- rb %>% pivot_longer(-domain, names_to = "judgement", values_to = "pct") %>%
    mutate(judgement = factor(judgement, c("low", "unclear", "high")),
           domain = str_replace_all(domain, "_", " "),
           domain = reorder(domain, ifelse(judgement == "low", pct, 0), sum))
  p <- ggplot(rl, aes(pct, domain, fill = judgement)) +
    geom_col(width = .7) +
    scale_fill_manual(NULL, values = c(low = "#2e8b57", unclear = "grey75", high = WARN),
                      labels = c("low risk", "unclear", "high risk")) +
    scale_x_continuous("% of studies", expand = expansion(mult = c(0, .02))) +
    labs(y = NULL, title = sprintf("Risk of bias across %s included studies (SYRCLE)",
                                   comma(nrow(read_csv(file.path(A, "rob_by_study.csv"), show_col_types = FALSE)))),
         subtitle = "'Not described' is judged unclear, never low risk, so the grey band measures what is not reported",
         caption = "Allocation concealment and random housing are unclear in over 99% of studies.")
  save_fig(p, "F08_risk_of_bias", 8.5, 4.5)
}

# ---- F09 power actually achieved -------------------------------------------
pw <- rd("fig_power.csv")
if (!is.null(pw)) {
  pw3 <- pw %>% filter(reduction == 0.30)
  # Power here is computed from the group's own n against the pooled CV, so it is a function of n and
  # nothing else: 31 distinct group sizes give 31 distinct values. Drawn as a histogram it grew a comb of
  # empty bins that looked like structure in the data and was an artefact of binning a discrete variable.
  # One bar per group size says what is actually there.
  pw3s <- pw3 %>% count(n, power_pooled, name = "groups")
  p <- ggplot(pw3s, aes(power_pooled, groups)) +
    geom_col(width = .011, fill = alpha(WARN, .8)) +
    geom_vline(xintercept = .8, linetype = 2, colour = "grey25") +
    annotate("text", x = .8, y = Inf, label = "  conventional 80% target", hjust = 0, vjust = 1.6, size = 3.2, colour = "grey25") +
    scale_x_continuous("Power to detect a 30% reduction in infarct volume", labels = percent_format(accuracy = 1)) +
    labs(y = "Control groups",
         title = sprintf("Most published experiments could not have detected the effects they sought"),
         subtitle = sprintf("Median group size %d animals; %.0f%% of groups fall below 50%% power and %.0f%% below 80%%",
                            as.integer(median(pw3$n)), 100 * mean(pw3$power_pooled < .5), 100 * mean(pw3$power_pooled < .8)),
         caption = "Power computed from each group's own n and the pooled CV, assuming the treated arm has the same n (treated n was not extracted).")
  save_fig(p, "F09_achieved_power", 8, 5)
}

# ---- F10 Taylor's law -------------------------------------------------------
tl <- rd("fig_taylor.csv"); tf <- rd("fig_taylor_fit.csv")
if (!is.null(tl)) {
  sl <- tf$estimate[tf$term == "ln_mean"]; lo <- tf$ci_lo[tf$term == "ln_mean"]; hi <- tf$ci_hi[tf$term == "ln_mean"]
  tlw <- read_csv(file.path(A, "taylor_law.csv"), show_col_types = FALSE) %>%
    filter(scenario == "as_reported", subset != "ALL units")
  tl$unit_label <- unit_lab(tl$unit_category)
  p <- ggplot(tl, aes(ln_mean, ln_sd)) +
    geom_point(aes(colour = unit_label), alpha = .4, size = 1) +
    geom_smooth(method = "lm", formula = y ~ x, colour = ACC, se = FALSE, linewidth = .9) +
    geom_abline(slope = 1, intercept = median(tl$ln_sd - tl$ln_mean), linetype = 2, colour = WARN) +
    annotate("text", x = Inf, y = -Inf, hjust = 1.03, vjust = -1.2, size = 3.2, colour = "grey25",
             # The pooled slope averages units whose own slopes differ, and pooling across units of
             # different scale pulls it toward 1, so the panel carries the within-unit range as well.
             label = sprintf(paste("pooled slope %.2f (95%% CI %.2f-%.2f); within units %.2f to %.2f",
                                   "\ndashed: slope 1 = constant CV"),
                             sl, lo, hi,
                             min(tlw$slope, na.rm = TRUE), max(tlw$slope, na.rm = TRUE))) +
    scale_colour_brewer("Unit", palette = "Set2") +
    labs(x = "ln(mean infarct volume)", y = "ln(SD)",
         title = "Variability grows more slowly than the infarct itself",
         subtitle = "A slope below 1 means the coefficient of variation falls as infarcts get larger, so it is not fully scale-free",
         caption = "Multilevel fit (study / group). Part of the difference in CV between strata reflects their different mean infarct sizes.")
  save_fig(p, "F10_taylor_law", 8, 5.5)
}

# ---- F11 variance decomposition ---------------------------------------------
vc <- rd("fig_variance.csv")
if (!is.null(vc)) {
  # F11 is the third figure that showed these strata under the pipeline's identifiers. Same map.
  # A variance component estimated at the boundary (zero) is marked, because the figure would
  # otherwise present "no between-study variance" as a finding rather than as a model at its limit.
  vc <- vc %>% mutate(level = ifelse(level == "all units", "All units", unit_lab(level)),
                      level = ifelse(pct_between_studies < 0.5, paste0(level, " *"), level))
  vl <- vc %>% select(level, groups, studies, pct_between_studies, pct_within_study, pct_sampling) %>%
    pivot_longer(starts_with("pct_"), names_to = "source", values_to = "pct") %>%
    mutate(source = recode(source, pct_between_studies = "between studies (laboratory, setting)",
                           pct_within_study = "between groups within a study (protocol)",
                           pct_sampling = "sampling error"),
           source = factor(source, c("between studies (laboratory, setting)",
                                     "between groups within a study (protocol)", "sampling error")),
           level = reorder(level, ifelse(source == "between studies (laboratory, setting)", pct, 0), sum))
  p <- ggplot(vl, aes(pct, level, fill = source)) +
    geom_col(width = .7) +
    scale_fill_manual(NULL, values = c(ACC, "#e8a33d", "grey78")) +
    scale_x_continuous("% of total variance in ln(CV)", expand = expansion(mult = c(0, .02))) +
    labs(y = NULL, title = "Variability lives between laboratories, not between protocols",
         subtitle = "Most of the heterogeneity sits between studies, so standardising protocols within a laboratory addresses the smaller share",
         caption = paste("Variance components from the multilevel model (random intercepts for study and for",
                         "group within study). * marks a between-study component estimated at zero, which is the",
                         "model at its boundary on few studies rather than an absence of between-laboratory variation.")) +
    theme(legend.position = "bottom")
  save_fig(p, "F11_variance_decomposition", 8.5, 5)
}

# ---- F12 funnel of the mean infarct volume -----------------------------------
fm <- prim %>% filter(unit_category == "mm3") %>% mutate(prec = 1 / sqrt(n))
if (nrow(fm) > 30) {
  p <- ggplot(fm, aes(mean_final, prec)) +
    geom_point(alpha = .35, size = 1, colour = "grey25") +
    geom_smooth(method = "lm", formula = y ~ x, colour = WARN, se = FALSE, linewidth = .8) +
    scale_y_reverse("Imprecision  1 / sqrt(n)") +
    scale_x_continuous("Mean infarct volume of the control group (mm\u00b3)") +
    labs(title = "Mean infarct volume against study size",
         subtitle = sprintf("Control groups reported in mm3 (n = %d)", nrow(fm)),
         caption = "A gradient here would suggest that smaller studies report systematically different infarct sizes.")
  save_fig(p, "F12_funnel_mean", 7.5, 5)
}

# ---- F13 heatmap of the CV ---------------------------------------------------
hm <- rd("fig_heatmap.csv")
if (!is.null(hm)) {
  hm <- hm %>% mutate(duration_band = factor(duration_band, c("\u226445 min", "60 min", "90 min", ">90 min", "not reported")),
                      unit_category = unit_lab(unit_category))
  p <- ggplot(hm, aes(duration_band, unit_category, fill = cv_median)) +
    geom_tile(colour = "white", linewidth = .6) +
    geom_text(aes(label = sprintf("%.2f\n(%d)", cv_median, groups)), size = 2.8, colour = "grey15", lineheight = .9) +
    facet_wrap(~ species) +
    scale_fill_gradient("Median CV", low = "#dff0e4", high = WARN) +
    labs(x = "Occlusion duration", y = NULL, title = "Where the low-variability models are",
         subtitle = "Median CV by species, occlusion duration and unit; cells with at least 5 control groups",
         caption = "Number of control groups in brackets. Compare cells within a unit, since the CV is not fully scale-free (Figure 10).") +
    theme(axis.text.x = element_text(angle = 30, hjust = 1))
  save_fig(p, "F13_cv_heatmap", 9, 5)
}

# ---- S01 digitisation validation (Bland-Altman) -------------------------------
pv <- read_csv("data/processed/extraction/pipeline_validation.csv", show_col_types = FALSE)  # lives under extraction/, not analysis/
if (!is.null(pv)) {
  ba <- pv %>% filter(!is.na(final_mean), !is.na(true_mean)) %>%
    mutate(avg = (final_mean + true_mean) / 2, diff_pct = 100 * (final_mean - true_mean) / true_mean)
  lim <- quantile(ba$diff_pct, c(.025, .975), na.rm = TRUE)
  p <- ggplot(ba, aes(avg, diff_pct)) +
    geom_hline(yintercept = 0, colour = "grey60") +
    geom_hline(yintercept = lim, linetype = 2, colour = WARN) +
    geom_point(alpha = .6, size = 1.4, colour = ACC) +
    scale_x_log10("Mean of the published and digitised values (log scale)") +
    scale_y_continuous("Difference from the published value (%)") +
    coord_cartesian(ylim = c(-120, 120)) +
    annotate("text", x = Inf, y = Inf, hjust = 1.04, vjust = 1.6, size = 2.9, colour = "grey45",
             label = {n <- sum(abs(ba$diff_pct) > 120)
                      if (n == 0) "" else sprintf("%d reading above the axis (%+.0f%%)", n,
                                                  ba$diff_pct[which.max(abs(ba$diff_pct))])}) +
    labs(title = "Validation of the assisted digitisation against published values",
         # The median was hardcoded here as 0.43%, and report 08 copied the string. The data give 0.42%.
         # It is computed now, so the figure and the files cannot drift apart again.
         subtitle = sprintf(paste("%d control groups whose value appears both as a number and in a figure;",
                                  "median absolute error %.2f%%, and %.0f%% of readings within 5%%"),
                            nrow(ba), median(abs(ba$diff_pct)), 100 * mean(abs(ba$diff_pct) <= 5)),
         caption = paste("Dashed lines: 2.5th and 97.5th percentiles of the difference, not mean +/- 1.96 SD.",
                         "Accuracy is close to bimodal:", sum(abs(ba$diff_pct) > 20), "of", nrow(ba),
                         "readings are wrong by more than 20%, and almost all the rest by less than 5%."))
  save_fig(p, "S01_digitisation_validation", 8, 5)
}

# ---- S02 attrition reporting and apparent variability --------------------------
att <- prim %>% left_join(read_csv("data/processed/extraction/final_articles.csv", show_col_types = FALSE) %>%
                            select(study_id = screen_id, study_mortality_reported, study_exclusions_reported), by = "study_id") %>%
  mutate(rep = case_when(
    tolower(study_mortality_reported) %in% c("yes", "zero_stated") & tolower(study_exclusions_reported) %in% c("yes", "zero_stated") ~ "both reported",
    tolower(study_mortality_reported) %in% c("yes", "zero_stated") | tolower(study_exclusions_reported) %in% c("yes", "zero_stated") ~ "one reported",
    TRUE ~ "neither reported"),
    rep = factor(rep, c("both reported", "one reported", "neither reported")))
p <- ggplot(att, aes(rep, cv)) +
  geom_boxplot(outlier.shape = NA, fill = alpha(WARN, .13), colour = WARN, width = .5) +
  geom_jitter(width = .15, alpha = .18, size = .8, colour = "grey30") +
  stat_summary(fun = median, geom = "text", aes(label = sprintf("%.2f", after_stat(y))), vjust = -1.4, size = 3.1, colour = WARN) +
  # coord_cartesian, not scale_y_continuous(limits), so the zoom hides points without removing them.
  # With the scale limit the boxplot and the printed medians were computed on the truncated sample, and
  # two of the five medians printed one hundredth low.
  scale_y_continuous("Coefficient of variation", labels = percent_format(accuracy = 1)) +
  coord_cartesian(ylim = c(0, 1)) +
    annotate("text", x = Inf, y = Inf, hjust = 1.04, vjust = 1.6, size = 2.9, colour = "grey45",
             label = sprintf("%d groups above 100%% not shown", sum(att$cv > 1, na.rm = TRUE))) +
  labs(x = "What the study reports about mortality and exclusions",
       title = "Studies that do not report attrition look less variable",
       subtitle = local({
         a <- read_csv(file.path(A, "secondary_attrition.csv"), show_col_types = FALSE) %>%
           filter(grepl("neither", term))
         sprintf("Adjusted CV ratio %.2f (95%% CI %.2f-%.2f) for studies reporting neither, against those reporting both",
                 a$ratio[1], a$ci_lo[1], a$ci_hi[1]) }),
       caption = "Animals that die or are excluded are usually the extreme ones, so omitting them makes a model appear more homogeneous than it is.")
save_fig(p, "S02_attrition_reporting", 8, 5)

cat(sprintf("\n%d files written to %s/\n", length(list.files(OUT)), OUT))
saveRDS(PLOTS, file.path(A, "figure_objects.rds"))
cat(sprintf("%d plot objects saved for the composite figures\n", length(PLOTS)))
