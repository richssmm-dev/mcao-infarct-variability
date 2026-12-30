# 76_prisma_figure.R   (phase 6)
# The PRISMA 2020 flow diagram, drawn properly: phase bands down the left, a single spine of boxes, and the
# records leaving at each junction shown to the right. Counts come from fig_prisma.csv (61_figure_data.R),
# which derives them from the source tables and refuses to write unless every junction balances.
#
# This review needs three boxes a standard template does not have, so they are drawn and labelled rather than
# folded into something else: the two-phase subsampling that deliberately leaves records unsought, the journal
# restriction, and the 273 stratum B texts obtained outside the random draw, which enter sideways and are used
# only in sensitivity analyses. An arrow INTO the spine is drawn in a different colour from the ones leaving it.
#
# Output: figures/F01_prisma_flow.png and .pdf
# Run: Rscript analysis/76_prisma_figure.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(ggplot2); library(scales); library(stringr)})
A <- "data/processed/analysis"
# FIG_BARE=1 writes the flow without its title, subtitle and caption into figures/submission/, because a
# journal puts those in the legend. The annotated version stays in figures/ (see 62_figures.R).
BARE <- identical(Sys.getenv("FIG_BARE"), "1")
OUT  <- if (BARE) file.path("figures", "submission") else "figures"
dir.create(OUT, showWarnings = FALSE, recursive = TRUE)
pr <- read_csv(file.path(A, "fig_prisma.csv"), show_col_types = FALSE)
gv <- function(x) { v <- pr$n[match(x, pr$step)]; if (is.na(v)) stop("missing PRISMA step: ", x); v }

# Black and white throughout, for journals that charge for colour. The one arrow that points INTO the flow
# (the stratum B texts) was distinguished by colour; it is now distinguished by a dashed line and a dashed
# box, which survives photocopying and greyscale printing as colour does not.
INK <- "black"; OUTB <- "grey25"; INB <- "black"; BAND <- "grey92"; BANDTXT <- "grey25"

# ---- the spine ---------------------------------------------------------------
spine <- tribble(
  ~phase,           ~label,                                                        ~n,
  "Identification", "Records identified in five databases",                        gv("records identified in five databases"),
  "Identification", "Unique records after duplicates removed",                     gv("unique records"),
  "Screening",      "Records randomly sampled and screened\non title and abstract", gv("records randomly sampled and screened on title and abstract"),
  "Screening",      "Advanced to full-text retrieval",                             gv("advanced to full-text retrieval"),
  "Eligibility",    "Full texts sought",                                           gv("full texts sought"),
  "Eligibility",    "Full texts assessed for eligibility",                         gv("full texts assessed"),
  "Included",       "Studies included in the review",                              gv("included in the review"),
  "Included",       "Studies included in the synthesis",                           gv("included in the synthesis"),
  "Included",       "Control groups extracted",                                    gv("control groups extracted"),
  "Included",       "Control groups analysed",                                     gv("control groups analysed"),
  "Included",       "Control groups in the primary analysis",                      gv("control groups in the primary analysis")) %>%
  mutate(row = row_number(),
         txt = paste0(label, "\n", "n = ", comma(n)),
         lines = str_count(txt, "\n") + 1)

# ---- what leaves (or joins) at each junction ---------------------------------
exits <- tribble(
  ~after,                                   ~label,                                                     ~n,                                   ~dir,
  "Records identified in five databases",   "Duplicate records removed",                                gv("duplicate records removed"),      "out",
  "Unique records after duplicates removed","Outside 2000-2025, preprints, automated screening rule",   gv("not eligible for sampling (outside 2000-2025, preprints, automated rule)"), "out",
  "Unique records after duplicates removed","Not selected for screening (random sample)",               gv("not selected for screening (random sample)"), "out",
  "Records randomly sampled and screened\non title and abstract", "Excluded on title and abstract",     gv("excluded on title and abstract"), "out",
  "Advanced to full-text retrieval",        "Two-phase subsampling",                                    gv("not sampled (two-phase subsampling)"), "out",
  "Advanced to full-text retrieval",        "Journal restriction",                                      gv("not sought (journal restriction)"), "out",
  "Full texts sought",                      "Not retrieved",                                            gv("not retrieved"),                  "out",
  "Full texts sought",                      "No retrieval outcome recorded",                            gv("no retrieval outcome recorded"),  "out",
  "Full texts sought",                      "File is not the article",                                  gv("file is not the article"),        "out",
  "Full texts assessed for eligibility",    "Excluded at full text",                                    gv("excluded at full text"),          "out",
  "Full texts assessed for eligibility",    "Duplicate publication",                                    gv("duplicate publications removed"), "out",
  "Studies included in the review",         "No usable control-group data",                             gv("excluded from the synthesis: no usable control-group data"), "out",
  "Control groups extracted",               "Secondary measures of the same animals",                   gv("secondary measures of the same animals"), "out",
  "Control groups extracted",               "Groups from studies not included in the synthesis",        gv("groups from studies not included in the synthesis"), "out",
  "Control groups analysed",                "Value only in a figure, or no usable mean, SD and n",      gv("not in the primary analysis"), "out")

joins <- tribble(
  ~after,              ~label,                                                        ~n,
  "Full texts sought", "Stratum B texts obtained outside the random draw,\nused only in sensitivity analyses",
                       gv("stratum B full texts obtained outside the draw (sensitivity only)"))

# One box per junction, listing what leaves there. Several thin boxes stacked in the gap between two spine
# boxes collide and the connectors then cut across them, so each junction gets a single box instead - and the
# spine is then spaced to FIT those boxes rather than at a fixed interval, which is what made them overlap.
BX0 <- 0.6; BX1 <- 4.5; BUS <- BX1 + 0.30; SX0 <- BX1 + 0.62; SX1 <- 8.75
# The y axis has no natural scale, so fix one: IPU inches per y unit. Every box height is then derived from
# the actual font size instead of guessed, and the figure's height is derived from the layout rather than set
# by hand - which is what made the text overflow once the spacing grew.
IPU   <- 0.42                      # inches per y unit
SZ_SP <- 3.05; SZ_SD <- 2.60       # ggplot text sizes: spine and side
pt_in <- function(sz) sz * 2.845 / 72
LINE   <- pt_in(SZ_SP) * 1.15 / IPU          # one spine line, in y units
LINE_S <- pt_in(SZ_SD) * 1.20 / IPU          # one side line, in y units
spine <- spine %>% mutate(bh = 0.5 * LINE + LINE * lines / 2)
BH <- max(spine$bh)

blocks <- exits %>% group_by(after) %>%
  summarise(n_total = sum(n),
            body = paste0(sprintf("%s  (n = %s)", label, comma(n)), collapse = "\n"),
            k = n(), .groups = "drop") %>%
  mutate(body = ifelse(k > 1, paste0(sprintf("Records leaving here  (n = %s)", comma(n_total)), "\n", body), body),
         lines = str_count(body, "\n") + 1,
         h = 0.5 * LINE_S + LINE_S * lines / 2, dir = "out")
jn <- joins %>% mutate(body = sprintf("%s  (n = %s)", label, comma(n)),
                       lines = str_count(body, "\n") + 1,
                       h = 0.5 * LINE_S + LINE_S * lines / 2, dir = "in")

# Space required below each spine box: enough for its own side block, plus the incoming one where both land
# at the same junction.
need <- spine %>% select(label, row) %>%
  left_join(blocks %>% select(label = after, ho = h), by = "label") %>%
  left_join(jn %>% select(label = after, hi = h), by = "label") %>%
  mutate(ho = coalesce(ho, 0), hi = coalesce(hi, 0),
         span = ifelse(hi > 0, 2 * ho + 2 * hi + 0.34, 2 * ho + 0.22),
         gapsize = pmax(0.95, span + 2 * BH + 0.12))

ys <- numeric(nrow(spine)); ys[nrow(spine)] <- 0
for (i in seq(nrow(spine) - 1, 1)) ys[i] <- ys[i + 1] + need$gapsize[i]
spine <- spine %>% mutate(y = ys)
bands <- spine %>% group_by(phase) %>%
  summarise(lo = min(y - bh) - 0.22, hi = max(y + bh) + 0.22, .groups = "drop")

pos <- spine %>% select(after = label, ay = y, row) %>%
  left_join(need %>% select(after = label, gapsize), by = "after") %>%
  mutate(gap = ay - gapsize / 2)
blocks <- blocks %>% left_join(pos, by = "after") %>%
  left_join(jn %>% select(after, hj = h), by = "after") %>%
  mutate(y = ifelse(is.na(hj), gap, gap + hj + 0.14 + h))
jn <- jn %>% left_join(pos, by = "after") %>%
  left_join(blocks %>% select(after, hb = h), by = "after") %>%
  mutate(y = gap - hb - 0.14 - h + hb)

p <- ggplot() +
  geom_rect(data = bands, aes(xmin = -0.62, xmax = -0.08, ymin = lo, ymax = hi), fill = BAND, colour = NA) +
  geom_text(data = bands, aes(-0.35, (lo + hi) / 2, label = toupper(phase)), angle = 90,
            size = 2.9, colour = BANDTXT, fontface = "bold") +
  geom_segment(data = spine %>% mutate(ynext = lead(y), bhn = lead(bh)) %>% filter(!is.na(ynext)),
               aes(x = (BX0 + BX1) / 2, xend = (BX0 + BX1) / 2, y = y - bh, yend = ynext + bhn),
               colour = "grey45", linewidth = .45,
               arrow = arrow(length = unit(.17, "cm"), type = "closed")) +
  geom_rect(data = spine, aes(xmin = BX0, xmax = BX1, ymin = y - bh, ymax = y + bh),
            fill = "white", colour = "grey30", linewidth = .55) +
  geom_text(data = spine, aes((BX0 + BX1) / 2, y, label = txt), size = SZ_SP, colour = INK, lineheight = 1.15) +
  # exits: leave the spine's vertical run, never the box itself
  geom_segment(data = blocks, aes(x = (BX0 + BX1) / 2, xend = BUS, y = gap, yend = gap), colour = OUTB, linewidth = .4) +
  geom_segment(data = blocks, aes(x = BUS, xend = BUS, y = gap, yend = y), colour = OUTB, linewidth = .4) +
  geom_segment(data = blocks, aes(x = BUS, xend = SX0, y = y, yend = y), colour = OUTB, linewidth = .4,
               arrow = arrow(length = unit(.13, "cm"), type = "closed")) +
  geom_rect(data = blocks, aes(xmin = SX0, xmax = SX1, ymin = y - h, ymax = y + h),
            fill = "white", colour = OUTB, linewidth = .4) +
  geom_text(data = blocks, aes(SX0 + 0.14, y, label = body),
            hjust = 0, size = SZ_SD, colour = OUTB, lineheight = 1.2) +
  # the one arrow that points inwards
  geom_segment(data = jn, aes(x = SX0, xend = BUS, y = y, yend = y), colour = INB, linewidth = .4, linetype = "22") +
  geom_segment(data = jn, aes(x = BUS, xend = BUS, y = y, yend = gap), colour = INB, linewidth = .4, linetype = "22") +
  geom_segment(data = jn, aes(x = BUS, xend = (BX0 + BX1) / 2, y = gap, yend = gap), colour = INB, linewidth = .4,
               linetype = "22", arrow = arrow(length = unit(.13, "cm"), type = "closed")) +
  geom_rect(data = jn, aes(xmin = SX0, xmax = SX1, ymin = y - h, ymax = y + h),
            fill = "white", colour = INB, linewidth = .45, linetype = "22") +
  geom_text(data = jn, aes(SX0 + 0.14, y, label = body), hjust = 0, size = SZ_SD, colour = INB, lineheight = 1.2) +
  scale_x_continuous(limits = c(-0.68, 8.9), expand = c(0, 0)) +
  scale_y_continuous(expand = expansion(mult = .04)) +
  labs(title = "Flow of records through the review",
       subtitle = paste("Screening ran on a random sample of the eligible literature, and a two-phase design left",
                        "part of it deliberately unsought.\nSolid boxes on the right: records leaving the flow.",
                        "The dashed box is the one group that joins it, used only in sensitivity analyses."),
       caption = paste("Every junction balances. 'No usable control-group data' covers eligible studies whose",
                       "control value exists only in an unavailable figure, whose group n\nis never stated, or whose",
                       "only measure is not a comparable infarct volume; PRISMA 2020 places these inside the review",
                       "and outside the synthesis.")) +
  theme_void(base_size = 11) +
  theme(plot.title = element_text(face = "bold", size = 13, margin = margin(b = 4)),
        plot.subtitle = element_text(colour = "grey35", size = 8.4, lineheight = 1.15, margin = margin(b = 12)),
        plot.caption = element_text(hjust = 0, colour = "grey45", size = 7.4, lineheight = 1.15, margin = margin(t = 12)),
        plot.margin = margin(14, 14, 10, 8))

if (BARE) p <- p + labs(title = NULL, subtitle = NULL, caption = NULL)

# Height follows the layout, so the scale stays at IPU inches per y unit whatever the content does.
yspan <- (max(spine$y + spine$bh) - min(spine$y - spine$bh))
# 2.5 in for title, subtitle and caption; the bare version needs only the plot margins back.
FIG_H <- yspan * IPU + if (BARE) 0.5 else 2.5
FIG_W <- 10.3
cat(sprintf("layout: %.2f y units tall -> %.1f x %.1f in\n", yspan, FIG_W, FIG_H))
ggsave(file.path(OUT, "F01_prisma_flow.png"), p, width = FIG_W, height = FIG_H, dpi = 220, bg = "white")
ggsave(file.path(OUT, "F01_prisma_flow.pdf"), p, width = FIG_W, height = FIG_H, device = cairo_pdf, bg = "white")
cat(sprintf("written: %s/F01_prisma_flow.png and .pdf\n", OUT))
