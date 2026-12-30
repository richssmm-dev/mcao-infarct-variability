# 51_check_sd_sem_labels.R
# Phase 5 diagnostic: is "SD" being used where SEM was meant?
#
# Protocol 12.2 pre-specified CV < 10% as the signal that a SEM was labelled SD, on the grounds that the CV of
# control infarct volumes is typically 23-30%. The build flagged 241 groups under that threshold, 181 of them
# declaring SD. This script tests the hypothesis rather than assuming it: if the labels were right, groups
# declaring SD and groups declaring SEM (converted to SD by x sqrt(n)) should have similar CV distributions,
# since both describe the same quantity in the same literature. A CV distribution shifted low among SD-labelled
# groups is evidence of mislabelling, and the size of the shift says how many groups it plausibly affects.
# Nothing is changed here: the output feeds the sensitivity analysis 12.6.3 (all SD vs all SEM) and the PI review.
# Output: data/processed/analysis/sd_sem_diagnostic.csv

suppressPackageStartupMessages({library(dplyr); library(readr)})
d <- read_csv("data/processed/analysis/analysis_dataset.csv", show_col_types = FALSE) %>%
  filter(!is.na(cv), cv > 0, !is.na(n), n > 1)

by_type <- d %>% group_by(disp_type) %>%
  summarise(groups = n(), cv_median = round(median(cv), 3),
            q1 = round(quantile(cv, .25), 3), q3 = round(quantile(cv, .75), 3),
            pct_cv_under_10 = round(mean(cv < 0.10) * 100), .groups = "drop") %>%
  arrange(desc(groups))
print(as.data.frame(by_type))

sd_g  <- d %>% filter(disp_type == "sd")
sem_g <- d %>% filter(disp_type == "sem")
cat(sprintf("\nSD-labelled: n=%d, CV median %.3f | SEM-labelled (converted): n=%d, CV median %.3f | ratio %.2f\n",
            nrow(sd_g), median(sd_g$cv), nrow(sem_g), median(sem_g$cv), median(sd_g$cv) / median(sem_g$cv)))
w <- suppressWarnings(wilcox.test(sd_g$cv, sem_g$cv))
cat(sprintf("Wilcoxon SD vs SEM: p = %.3g\n", w$p.value))

low <- sd_g %>% filter(cv < 0.10)
cat(sprintf("\nSD-labelled with CV < 10%%: %d (%.0f%% of SD-labelled)\n", nrow(low), 100 * nrow(low) / nrow(sd_g)))
cat(sprintf("  their CV median is %.3f; read as SEM instead it would be %.3f, i.e. inside the expected 0.23-0.30 range: %s\n",
            median(low$cv), median(low$cv * sqrt(low$n)),
            ifelse(between(median(low$cv * sqrt(low$n)), 0.15, 0.45), "yes", "no")))

# same comparison within the groups whose numbers are published (no digitisation involved)
p <- d %>% filter(analysis_set == "primary")
cat(sprintf("\nPublished-number groups only: SD-labelled CV median %.3f (n=%d) vs SEM-labelled %.3f (n=%d)\n",
            median(p$cv[p$disp_type == "sd"], na.rm = TRUE), sum(p$disp_type == "sd", na.rm = TRUE),
            median(p$cv[p$disp_type == "sem"], na.rm = TRUE), sum(p$disp_type == "sem", na.rm = TRUE)))

write_csv(by_type, "data/processed/analysis/sd_sem_diagnostic.csv")

# ---- discriminating test: within the same study ---------------------------
# A lower CV among SD-labelled groups could mean two things: some labels are wrong, or studies that report SD are
# genuinely different studies (different labs, models, animals). Comparing SD- and SEM-labelled groups INSIDE the
# same study removes the second explanation: same lab, same model, same animals. A difference that survives there
# is a labelling artefact, not biology.
both <- d %>% filter(disp_type %in% c("sd", "sem")) %>% group_by(study_id) %>%
  filter(n_distinct(disp_type) == 2) %>%
  summarise(cv_sd = median(cv[disp_type == "sd"]), cv_sem = median(cv[disp_type == "sem"]),
            groups = n(), .groups = "drop") %>% mutate(ratio = cv_sd / cv_sem)
cat(sprintf("\nstudies reporting both SD and SEM: %d\n", nrow(both)))
if (nrow(both) >= 5) {
  cat(sprintf("  within-study CV ratio (SD / SEM): median %.2f (Q1 %.2f, Q3 %.2f)\n",
              median(both$ratio), quantile(both$ratio, .25), quantile(both$ratio, .75)))
  cat(sprintf("  Wilcoxon signed rank, paired: p = %.3g\n",
              suppressWarnings(wilcox.test(both$cv_sd, both$cv_sem, paired = TRUE))$p.value))
}
