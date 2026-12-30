# 110_composite_figures.R   (phase 8)
# Assemble the manuscript's figures from the plot objects 62_figures.R saved. Reading the same
# objects, rather than redrawing the panels here, is what keeps a panel identical to the data behind
# the single-panel file it came from.
#
#   Figure 1  the PRISMA flow, on its own: a different kind of object, not a data panel
#   Figure 2  A to F, the variability itself and where it sits
#   Figure 3  A to F, what it depends on and what it costs
#   Figure S1 to S3, the supplement
#
# Two things the saved objects need before they can share a page. theme_set() applies to the session
# that draws, not to the object, so each panel is given the review's theme again here. And a few
# panels carry annotations sized for a full page that collide at half width; those are dropped, and
# the legend carries the same information instead.
#
# The AHA figure guidelines ask for panel letters uniform in size and style, at least 10 point, with
# little white space between panel and label, and no headings inside the image. The files are built
# at close to printed size so the letters are still 11 point when the journal lays them out.
#
# Output: figures/submission/Figure_1..3 and Figure_S1..S3, each as .png and .pdf
# Run: FIG_BARE=1 Rscript analysis/62_figures.R && Rscript analysis/110_composite_figures.R

suppressPackageStartupMessages({library(ggplot2); library(patchwork)})
A <- "data/processed/analysis"; OUT <- file.path("figures", "submission")
dir.create(OUT, showWarnings = FALSE, recursive = TRUE)
P <- readRDS(file.path(A, "figure_objects.rds"))

need <- function(n) {
  if (is.null(P[[n]])) stop("plot object missing: ", n, " (run 62_figures.R with FIG_BARE=1 first)")
  P[[n]]
}

# F06 is itself two stacked panels. Taken whole it would claim two tags and break the A-to-F scheme,
# so its first panel becomes Figure 3A and the reporting trend goes to the supplement on its own.
f06 <- need("F06_time_trend")
stopifnot(inherits(f06, "patchwork"))
f06_cv    <- f06[[1]]
f06_rigor <- f06[[2]]

# The panels are left as 62_figures.R drew them. The only thing applied here is the review's theme,
# because theme_set() acts on the session that draws and not on the saved object, so without it the
# panels would arrive in ggplot's default grey. Nothing is resized, rotated or dropped: an earlier
# version shrank the fonts and removed annotations to force six panels onto one page, and the result
# was six distorted panels rather than six of the figures that had already been checked.
panel <- function(p) p + theme_minimal(base_size = 11) +
  theme(panel.grid.minor = element_blank(),
        plot.title = element_blank(), plot.subtitle = element_blank(), plot.caption = element_blank(),
        plot.margin = margin(6, 10, 6, 6))

tagged <- function(x) x + plot_annotation(tag_levels = "A") &
  theme(plot.tag = element_text(face = "bold", size = 16), plot.tag.position = c(0.004, 0.99))

fig2 <- tagged(
  (panel(need("F02_cv_by_stratum")) | panel(need("F03_cv_distribution"))) /
  (panel(need("F11_variance_decomposition")) | panel(need("F10_taylor_law"))) /
  (panel(need("S02_attrition_reporting")) | panel(need("F07_funnel_cv"))))

fig3 <- tagged(
  (panel(f06_cv) | panel(need("F05_cv_by_duration"))) /
  (panel(need("F13_cv_heatmap")) | panel(need("F09_achieved_power"))) /
  (panel(need("F04_sample_size")) | panel(need("F12_funnel_mean"))))

# Two panels across and three down, each at the size its own file was drawn at, so a panel in the
# composite is the panel that was reviewed. The journal scales the file at production.
save_one <- function(p, name, w = 16, h = 16.5) {
  ggsave(file.path(OUT, paste0(name, ".png")), p, width = w, height = h, dpi = 200, bg = "white",
         limitsize = FALSE)
  ggsave(file.path(OUT, paste0(name, ".pdf")), p, width = w, height = h, device = cairo_pdf,
         bg = "white", limitsize = FALSE)
  cat(sprintf("  %-12s %.1f x %.1f in\n", name, w, h))
}

cat("manuscript figures\n")
for (ext in c("png", "pdf"))
  file.copy(file.path(OUT, paste0("F01_prisma_flow.", ext)),
            file.path(OUT, paste0("Figure_1.", ext)), overwrite = TRUE)
cat("  Figure_1     PRISMA flow, unchanged\n")
save_one(fig2, "Figure_2")
save_one(fig3, "Figure_3")

cat("supplemental figures\n")
save_one(panel(need("S01_digitisation_validation")), "Figure_S1", 8, 5.5)
save_one(panel(need("F08_risk_of_bias")), "Figure_S2", 8.5, 4.5)
save_one(panel(f06_rigor), "Figure_S3", 8, 5)
