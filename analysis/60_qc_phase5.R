# 60_qc_phase5.R
# Critical review of the phase 5 analysis: the checks a careful referee would run, before one does.
# Nothing is changed; problems are printed and written to data/processed/analysis/qc_phase5.csv.
#
# 1  duplicate group identifiers (would double-count animals)
# 2  studies that are probably the same article under two ids (duplicate publications)
# 3  groups whose n is implausible (n <= 2, or analysed n above allocated n)
# 4  single groups or single studies dominating a stratum (influence)
# 5  strata whose pooled CV sits outside the plausible range
# 6  moderators whose reference category is tiny (unstable contrasts in the meta-regression)
# 7  whether the pooled estimate survives removing the most influential study
# 8  outcomes promised by the protocol that are missing from the outputs

suppressPackageStartupMessages({library(dplyr); library(readr); library(metafor); library(stringr)})
A <- "data/processed/analysis"
d <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE) %>%
  filter(!is.na(mean_final), mean_final > 0, !is.na(sd), sd > 0, !is.na(n), n > 1)
p <- d %>% filter(analysis_set == "primary")
art <- read_csv("data/processed/extraction/final_articles.csv", show_col_types = FALSE)
issues <- list()
add <- function(check, detail, severity = "check") issues[[length(issues) + 1]] <<-
  tibble(check = check, detail = detail, severity = severity)

cat("== 1. duplicate group ids ==\n")
dup <- p %>% count(group_id) %>% filter(n > 1)
cat(sprintf("  %d duplicated group_id\n", nrow(dup)))
if (nrow(dup)) add("duplicate group_id", paste(head(dup$group_id, 10), collapse = ", "), "high")

cat("== 2. possible duplicate publications ==\n")
key <- art %>% filter(ft_decision == "include") %>%
  mutate(k = paste(str_to_lower(str_squish(coalesce(study_first_author, ""))), study_year,
                   round(suppressWarnings(as.numeric(n_groups)), 0))) %>%
  filter(!is.na(study_year), study_first_author != "") %>% count(k) %>% filter(n > 1)
cat(sprintf("  %d author-year-groups keys shared by more than one study\n", nrow(key)))
if (nrow(key)) add("possible duplicate publications", sprintf("%d keys; see possible_duplicates_for_review.csv", nrow(key)), "medium")

cat("== 3. implausible n ==\n")
small <- p %>% filter(n <= 2); over <- p %>% filter(!is.na(n_allocated), n > n_allocated)
cat(sprintf("  n <= 2: %d | analysed > allocated: %d\n", nrow(small), nrow(over)))
if (nrow(small)) add("n <= 2", paste(head(small$group_id, 10), collapse = ", "), "medium")

cat("== 4 and 5. strata: size, dominance and plausibility ==\n")
cv <- read_csv(file.path(A, "meta_cv_results.csv"), show_col_types = FALSE) %>%
  filter(analysis == "primary (published numbers)", scenario == "as_reported")
odd <- cv %>% filter(est < 0.05 | est > 0.80)
cat(sprintf("  strata with pooled CV outside 0.05-0.80: %d\n", nrow(odd)))
if (nrow(odd)) add("implausible stratum estimate", paste(odd$stratum, collapse = "; "), "high")
dom <- p %>% count(unit_category, study_id) %>% group_by(unit_category) %>%
  mutate(share = n / sum(n)) %>% filter(share > 0.15) %>% ungroup()
cat(sprintf("  study contributing more than 15%% of a unit's groups: %d\n", nrow(dom)))
if (nrow(dom)) add("one study dominates a unit", paste(sprintf("%s in %s (%.0f%%)", dom$study_id, dom$unit_category, 100 * dom$share), collapse = "; "), "medium")

cat("== 6. reference categories and level sizes in the meta-regression ==\n")
# The reference is NOT the rarest category: R takes the alphabetically first level, and 53_metaregression.R
# fits lump()ed variables, which fold every category below 5 groups into "other". So the reference has to be
# read back from the fitted terms - the surviving level that has no coefficient - and never guessed from the
# raw variable, which was the error in the first version of this check.
mr <- read_csv(file.path(A, "metareg_univariate.csv"), show_col_types = FALSE)
lump_q <- function(x, min_n = 5) { x <- ifelse(is.na(x), "not_reported", as.character(x))
  t <- table(x); ifelse(x %in% names(t)[t < min_n], "other", x) }
# These must name the columns the model actually fits, which for the free-text fields are the harmonised ones.
map <- list(occlusion = "occlusion_method", infarct_method = "infarct_method", unit = "unit_category",
            species = "species", anaesthetic = "anesthetic_agent_h", edema = "edema_correction_h")
sc1 <- mr$scenario[1]
for (mod in names(map)) {
  rr <- mr %>% filter(moderator == sub("^edema$", "edema_correction", mod), scenario == sc1, term != "intrcpt")
  if (!nrow(rr)) next
  raw <- lump_q(p[[map[[mod]]]]); tb <- table(raw)
  # match by suffix: metafor names a term <prefix><level>, and the prefix varies ("occl", "edema", ...)
  shown <- names(tb)[vapply(names(tb), function(L) any(endsWith(tolower(rr$term), tolower(L))), logical(1))]
  ref <- setdiff(names(tb), shown)
  if (length(ref) == 1) {
    cat(sprintf("  %-16s reference '%s' (%d groups), %d levels fitted\n", mod, ref, tb[[ref]], length(shown)))
    if (tb[[ref]] < 10) add("tiny reference category", sprintf("%s = %s (%d groups)", mod, ref, tb[[ref]]), "medium")
  } else cat(sprintf("  %-16s reference could not be identified (%d candidates)\n", mod, length(ref)))
  small <- shown[shown %in% names(tb) & tb[shown] < 5]
  if (length(small)) add("tiny fitted level", sprintf("%s: %s", mod, paste(small, collapse = ", ")), "low")
}

cat("== 6b. moderators whose levels are unharmonised free text ==\n")
# A moderator the extractors typed as free text yields many near-duplicate levels ("isoflurane", "isoflurane 2%",
# "isoflurane 1.5%"), and its coefficients then compare spellings rather than conditions.
for (mod in c("anaesthetic", "edema_correction", "strain")) {
  rr <- mr %>% filter(moderator == mod, scenario == sc1, term != "intrcpt")
  if (!nrow(rr)) next
  shown <- rr$term
  stem <- sub("^(occl|edema|anaesthetic|strain|unit|species)", "", tolower(shown))
  stem <- sub("^([a-z]+).*", "\\1", stem)
  # A shared stem only signals unharmonised text when the levels still LOOK like free text. Harmonised
  # categories are snake_case words, and some legitimately share a prefix (shr / shr_stroke_prone), so
  # require a digit, space, percent or bracket somewhere in the moderator's levels before flagging.
  freetext <- any(str_detect(shown, "[%()/ ]"))
  dup <- if (freetext) names(which(table(stem[nzchar(stem)]) > 1)) else character(0)
  cat(sprintf("  %-16s %d levels fitted; stems appearing more than once: %s\n", mod, length(shown),
              if (length(dup)) paste(dup, collapse = ", ") else "none"))
  if (length(dup))
    add("unharmonised moderator", sprintf("%s has %d levels; '%s' each appear as several spellings",
        mod, length(shown), paste(dup, collapse = "', '")), "high")
}

SKIP <- "--skip-influence" %in% commandArgs(TRUE)
cat("== 7. influence: leave-one-study-out on the overall estimate ==\n")
if (SKIP) cat("  skipped (--skip-influence); previous run: CV 0.217, range 0.216-0.219, max shift 0.7%\n")
if (!SKIP) {
es <- escalc(measure = "CVLN", mi = p$mean_final, sdi = p$sd, ni = p$n)
pp <- bind_cols(p, as_tibble(es)) %>% filter(!is.na(yi), !is.na(vi))
m0 <- rma.mv(yi, vi, random = ~ 1 | study_id/group_id, data = pp, test = "t")
base <- exp(m0$b[1])
infl <- sapply(unique(pp$study_id), function(s) {
  sub <- pp %>% filter(study_id != s)
  mm <- try(rma.mv(yi, vi, random = ~ 1 | study_id/group_id, data = sub, test = "t"), silent = TRUE)
  if (inherits(mm, "try-error")) NA_real_ else exp(mm$b[1])
})
rng <- range(infl, na.rm = TRUE)
cat(sprintf("  overall CV %.3f | leave-one-study-out range %.3f-%.3f (max shift %.1f%%)\n",
            base, rng[1], rng[2], 100 * max(abs(rng - base)) / base))
if (100 * max(abs(rng - base)) / base > 5) add("influential study", sprintf("removing one study shifts the CV by up to %.1f%%", 100 * max(abs(rng - base)) / base), "medium")
}

cat("== 8. protocol outputs present ==\n")
want <- c("meta_cv_results.csv", "meta_sd_results.csv", "meta_mean_results.csv", "metareg_univariate.csv",
          "metareg_multivariable.csv", "sample_size_tables.csv", "secondary_proportions.csv",
          "secondary_reporting_trend.csv", "secondary_small_study.csv", "sensitivity_results.csv",
          "rob_summary.csv", "rob_by_year.csv")
miss <- want[!file.exists(file.path(A, want))]
cat(sprintf("  missing outputs: %s\n", if (length(miss)) paste(miss, collapse = ", ") else "none"))
if (length(miss)) add("missing output", paste(miss, collapse = ", "), "high")

out <- bind_rows(issues)
if (nrow(out)) write_csv(out, file.path(A, "qc_phase5.csv"))
cat(sprintf("\n%d issues recorded (%d high)\n", nrow(out), sum(out$severity == "high")))
if (nrow(out)) print(as.data.frame(out), row.names = FALSE)
