# 61_figure_data.R
# Derived quantities the figures need that no earlier script produced. Each is written to its own CSV in
# data/processed/analysis/, so the plotting script (62_figures.R) only reads numbers and never recomputes an
# estimate: what a figure shows is then literally what came out of the model.
#
#  fig_power.csv       the statistical power each published control group actually had, given its own n and the
#                      pooled CV, to detect relative reductions of 20-50%. Assumes the treated arm has the same n
#                      as the control arm (treated n was not extracted) - an assumption to state in the caption.
#  fig_taylor.csv      ln(SD) against ln(mean) per group plus the fitted multilevel slope (Taylor's law). A slope
#                      of 1 means variability scales with the mean, which is what makes the CV the right summary;
#                      a slope away from 1 would undermine that premise, so the check belongs in the paper.
#  fig_variance.csv    variance components by level (between studies vs between groups within a study) for the
#                      overall model and per unit, with multilevel I2. Says whether variability lives between
#                      laboratories or between protocols within a laboratory.
#  fig_prisma.csv      counts for the PRISMA flow diagram, including this review's three non-inclusion routes.
#  fig_heatmap.csv     median CV by species x occlusion duration band x unit, for the niche map.
# Run: Rscript analysis/61_figure_data.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor); library(tidyr); library(jsonlite)})
A <- "data/processed/analysis"; E <- "data/processed/extraction"

d <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(!is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1)
p <- d %>% filter(analysis_set == "primary")
cvres <- read_csv(file.path(A, "meta_cv_results.csv"), show_col_types = FALSE)
cv_overall <- cvres %>% filter(analysis == "primary (published numbers)", scenario == "as_reported",
                               grepl("^ALL", stratum)) %>% pull(est) %>% first()

# ---- power actually achieved ---------------------------------------------
pw <- function(n, d, alpha = 0.05) {
  df <- 2 * (n - 1); ncp <- d * sqrt(n / 2); crit <- qt(1 - alpha / 2, df)
  pt(crit, df, ncp = ncp, lower.tail = FALSE) + pt(-crit, df, ncp = ncp)
}
power <- expand_grid(p %>% select(study_id, group_id, n, species, unit_category, cv_group = cv),
                     reduction = c(0.20, 0.30, 0.50)) %>%
  mutate(power_pooled = pw(n, reduction / cv_overall),
         power_own_cv = ifelse(is.na(cv_group) | cv_group <= 0, NA_real_, pw(n, reduction / cv_group)))
write_csv(power, file.path(A, "fig_power.csv"))
cat(sprintf("power: %d groups | median n %.0f | at a 30%% reduction, median power %.0f%%, share below 50%%: %.0f%%\n",
            n_distinct(power$group_id), median(p$n),
            100 * median(power$power_pooled[power$reduction == 0.30]),
            100 * mean(power$power_pooled[power$reduction == 0.30] < 0.5)))

# ---- Taylor's law ---------------------------------------------------------
tl <- p %>% mutate(ln_mean = log(mean_final), ln_sd = log(sd)) %>% filter(is.finite(ln_mean), is.finite(ln_sd))
es <- escalc(measure = "SDLN", mi = tl$mean_final, sdi = tl$sd, ni = tl$n)
tl2 <- bind_cols(tl, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))
mt <- rma.mv(yi ~ ln_mean, vi, random = ~ 1 | study_id/group_id, data = tl2, test = "t")
write_csv(tl %>% select(study_id, group_id, unit_category, species, n, mean_final, sd, ln_mean, ln_sd),
          file.path(A, "fig_taylor.csv"))
write_csv(tibble(term = rownames(mt$beta), estimate = as.numeric(mt$beta),
                 ci_lo = mt$ci.lb, ci_hi = mt$ci.ub, p = mt$pval),
          file.path(A, "fig_taylor_fit.csv"))
cat(sprintf("Taylor's law: slope %.3f (95%% CI %.3f-%.3f), p = %.3g | slope 1 means a constant CV\n",
            mt$b[2], mt$ci.lb[2], mt$ci.ub[2], mt$pval[2]))

# ---- variance components --------------------------------------------------
comp <- function(dat, label) {
  e <- escalc(measure = "CVLN", mi = dat$mean_final, sdi = dat$sd, ni = dat$n)
  dd <- bind_cols(dat, as_tibble(e)) %>% filter(!is.na(yi), !is.na(vi))
  if (nrow(dd) < 10 || n_distinct(dd$study_id) < 5) return(NULL)
  m <- try(rma.mv(yi, vi, random = ~ 1 | study_id/group_id, data = dd, test = "t"), silent = TRUE)
  if (inherits(m, "try-error")) return(NULL)
  samp <- (m$k - m$p) / sum(1 / dd$vi)
  tibble(level = label, groups = m$k, studies = n_distinct(dd$study_id),
         between_studies = m$sigma2[1], within_study = m$sigma2[2], sampling = samp,
         pct_between_studies = 100 * m$sigma2[1] / (sum(m$sigma2) + samp),
         pct_within_study = 100 * m$sigma2[2] / (sum(m$sigma2) + samp),
         pct_sampling = 100 * samp / (sum(m$sigma2) + samp))
}
vc <- bind_rows(comp(p, "all units"),
                bind_rows(lapply(unique(na.omit(p$unit_category)), function(u) comp(p %>% filter(unit_category == u), u))))
write_csv(vc, file.path(A, "fig_variance.csv"))
cat("variance components (% of total):\n"); print(as.data.frame(vc %>% mutate(across(where(is.numeric), ~ round(.x, 2)))), row.names = FALSE)

# ---- PRISMA counts --------------------------------------------------------
# Derived end to end from the source tables, with a reconciliation check at each junction. The earlier version
# took "full text sought" to be the single route labelled "PI to obtain" (680) and ended up with a box smaller
# than the one below it, and it labelled the 1,869 records that PASSED title/abstract screening as the records
# screened. Both are fixed here.
art  <- read_csv(file.path(E, "final_articles.csv"), show_col_types = FALSE)
jq <- jsonlite::fromJSON("reports/02_prisma_counts.json")
ta   <- read_csv("data/processed/screening_ta.csv", show_col_types = FALSE)
need <- read_csv("data/processed/fulltext_needed.csv", show_col_types = FALSE)
tp   <- read_csv("data/processed/fulltext_two_phase.csv", show_col_types = FALSE)
jfx  <- read_csv("data/processed/journal_filter_excluded.csv", show_col_types = FALSE)
nrr  <- read_csv("data/processed/fulltext_not_retrieved.csv", show_col_types = FALSE)
dups <- if (file.exists(file.path(E, "duplicate_decisions.csv")))
  read_csv(file.path(E, "duplicate_decisions.csv"), show_col_types = FALSE) else tibble(removed_study_id = character())
und  <- if (file.exists(file.path(E, "unclear_disposition.csv")))
  read_csv(file.path(E, "unclear_disposition.csv"), show_col_types = FALSE) else tibble(disposition = character())

id_col <- function(d) if ("screen_id" %in% names(d)) d$screen_id else d$record_id
sel   <- tp$screen_id[as.logical(tp$selected)]
jf_id <- id_col(jfx)
sought <- setdiff(sel, jf_id)
got_main <- art$screen_id[art$set == "main"]
nr_id <- nrr$screen_id
unresolved <- setdiff(sought, union(got_main, nr_id))

n_nr_file <- sum(und$disposition == "not_retrieved")
n_nodata  <- sum(und$disposition == "no_usable_data")
ndup      <- nrow(dups)
assessed  <- nrow(art) - n_nr_file
excluded  <- sum(art$ft_decision == "exclude")
in_review <- assessed - excluded - ndup
in_synth  <- in_review - n_nodata

prisma <- tibble(
  phase = c(rep("Identification", 4), rep("Screening", 4), rep("Eligibility", 6), rep("Included", 4)),
  step = c("records identified in five databases", "duplicate records removed", "unique records",
           "not eligible for sampling (outside 2000-2025, preprints, automated rule)",
           "not selected for screening (random sample)",
           "records randomly sampled and screened on title and abstract",
           "excluded on title and abstract", "advanced to full-text retrieval",
           "not sampled (two-phase subsampling)", "not sought (journal restriction)",
           "full texts sought", "not retrieved", "no retrieval outcome recorded",
           "stratum B full texts obtained outside the draw (sensitivity only)",
           "full texts held", "file is not the article", "full texts assessed",
           "excluded at full text"),
  n = c(jq$identification$records_identified_total, jq$identification$duplicate_records_removed,
        jq$identification$unique_records,
        jq$identification$unique_records - jq$universe$sampling_universe,
        jq$universe$sampling_universe - nrow(ta),
        nrow(ta), sum(ta$ta_decision == "exclude"), nrow(need),
        length(setdiff(tp$screen_id, sel)), length(intersect(sel, jf_id)),
        length(sought), length(intersect(nr_id, sought)), length(unresolved),
        sum(art$set == "sensitivity"), nrow(art), n_nr_file, assessed, excluded))
# The group chain, spelled out. It used to report "control groups extracted" as the file's row count
# minus ndup, which subtracts a count of duplicate PUBLICATIONS from a count of GROUPS. The deductions
# that actually take 2,039 extracted groups down to the analysed set are the secondary measures of the
# same animals and the groups belonging to the duplicate publication, and both are counted here.
fg       <- read_csv(file.path(E, "final_groups.csv"), show_col_types = FALSE)
n_extr   <- nrow(fg)
n_secnd  <- sum(fg$measure_role == "secondary", na.rm = TRUE)
# Groups extracted from studies that did not reach the synthesis: the duplicate publication, plus
# studies excluded or left unclear at full text whose groups had already been extracted. Ten groups
# from six studies, so it cannot be described as the duplicate alone.
kept_ids <- art$screen_id[art$ft_decision == "include" & !art$screen_id %in% dups$removed_study_id]
n_notinc <- sum(!fg$study_id %in% kept_ids & (is.na(fg$measure_role) | fg$measure_role != "secondary"))
n_analy  <- n_extr - n_secnd - n_notinc
# d is already filtered to usable rows here, so the guard reads the dataset again, unfiltered.
n_dataset <- nrow(read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE))
stopifnot(n_analy == n_dataset)   # must equal the analysis dataset, or the chain is telling a story

prisma <- bind_rows(prisma, tibble(
  phase = "Included",
  step = c("duplicate publications removed", "included in the review",
           "excluded from the synthesis: no usable control-group data", "included in the synthesis",
           "control groups extracted", "secondary measures of the same animals",
           "groups from studies not included in the synthesis", "control groups analysed",
           "not in the primary analysis", "control groups in the primary analysis"),
  n = c(ndup, in_review, n_nodata, in_synth,
        n_extr, n_secnd, n_notinc, n_analy, n_analy - nrow(p), nrow(p))))
write_csv(prisma, file.path(A, "fig_prisma.csv"))

gv <- function(x) prisma$n[match(x, prisma$step)]
chk <- function(ok, msg) if (!ok) stop("PRISMA does not balance: ", msg)
chk(gv("unique records") == jq$identification$records_identified_total - jq$identification$duplicate_records_removed, "identification")
chk(gv("advanced to full-text retrieval") == gv("records randomly sampled and screened on title and abstract") - gv("excluded on title and abstract"), "screening")
chk(gv("full texts sought") == gv("advanced to full-text retrieval") - gv("not sampled (two-phase subsampling)") - gv("not sought (journal restriction)"), "retrieval routes")
chk(gv("full texts held") == gv("full texts sought") - gv("not retrieved") - gv("no retrieval outcome recorded") + gv("stratum B full texts obtained outside the draw (sensitivity only)"), "texts held")
chk(gv("full texts assessed") == gv("full texts held") - gv("file is not the article"), "assessed")
chk(gv("included in the review") == gv("full texts assessed") - gv("excluded at full text") - gv("duplicate publications removed"), "review")
chk(gv("included in the synthesis") == gv("included in the review") - gv("excluded from the synthesis: no usable control-group data"), "synthesis")
chk(gv("included in the synthesis") == sum(art$ft_decision == "include") - ndup, "synthesis against the article table")
cat("PRISMA balances at every junction\n")
print(as.data.frame(prisma), row.names = FALSE)

# ---- heatmap --------------------------------------------------------------
hm <- p %>% mutate(duration_band = case_when(is.na(occlusion_duration_min) ~ "not reported",
                                             occlusion_duration_min <= 45 ~ "\u226445 min",
                                             occlusion_duration_min <= 60 ~ "60 min",
                                             occlusion_duration_min <= 90 ~ "90 min", TRUE ~ ">90 min")) %>%
  filter(!is.na(species), !is.na(unit_category)) %>%
  group_by(species, duration_band, unit_category) %>%
  summarise(groups = n(), cv_median = median(cv, na.rm = TRUE), .groups = "drop") %>% filter(groups >= 5)
write_csv(hm, file.path(A, "fig_heatmap.csv"))
cat(sprintf("heatmap cells with >=5 groups: %d\n", nrow(hm)))
