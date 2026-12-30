# 64_harmonise_moderators.R   (phase 5 correction, PI decision 2026-12-24)
#
# The extraction form asked for free text where it should have offered closed categories, so the same
# condition reaches the dataset under many spellings: isoflurane appears as "isoflurane", "isoflurane 2%",
# "isoflurane 1.5-2%", "isoflurane 5% induction, 1.5% maintenance"; "yes" for edema correction appears as
# itself and as a dozen formulas. 60_qc_phase5.R check 6b found the consequence - the meta-regression fitted
# 22 anaesthetic levels and compared spellings rather than conditions - and 63_extraction_agreement.R found
# the same fields disagreeing between the two extractions (anaesthetic 0.61, edema 0.70, filament 0.60).
#
# This script maps those values onto closed categories with ordered regular expressions, first match wins.
# It does NOT change any extracted value: the original stays in the dataset, each harmonised value goes in a
# new column, and every distinct original value is written to an audit table with the category it received and
# how many groups it covers, so the PI can check each decision and any error is traceable to its source.
# The script is idempotent - it always derives the harmonised columns from the originals.
#
# n_reported_how is deliberately NOT harmonised: its five values are already closed, and its low agreement
# (kappa 0.62, raw 0.75) is a real difference of judgement between extractors, which a dictionary cannot fix.
#
# Writes: data/processed/analysis/analysis_dataset.csv (adds *_h columns, originals untouched)
#         data/processed/analysis/moderator_harmonisation_audit.csv (every mapping, for checking)
# Run: Rscript analysis/64_harmonise_moderators.R

suppressPackageStartupMessages({library(dplyr); library(readr); library(purrr); library(stringr); library(tidyr)})
A <- "data/processed/analysis"
d <- read_csv(file.path(A, "analysis_dataset.csv"), show_col_types = FALSE)

# Ordered rules: c(regex, category). The first regex that matches the lower-cased original wins, so more
# specific patterns must come first ("wistar kyoto" before "wistar", "shrsp" before "shr").
RULES <- list(
  anesthetic_agent = list(
    c("isoflu|isofu|isolf",                               "isoflurane"),
    c("sevoflu",                                          "sevoflurane"),
    c("halothane|fluothane",                              "halothane"),
    c("propofol|diprivan",                                "propofol"),
    c("enflu|desflu|methoxyflu|\\bether\\b",              "other_volatile"),
    c("chloral\\s*hydrate|chloralhydrate",                "chloral_hydrate"),
    c("pentobarb|nembutal",                               "pentobarbital"),
    c("alpha[- ]?chloralose|a-chloralose|chloralose",     "alpha_chloralose"),
    c("phenobarb|barbital|barbitur",                      "other_barbiturate"),
    c("thiopent",                                         "thiopental"),
    c("ketamine|ketalar",                                 "ketamine"),
    c("zoletil|tiletamine|zolazepam",                     "tiletamine_zolazepam"),
    c("urethane|urethan",                                 "urethane"),
    c("tribromoethanol|avertin",                          "tribromoethanol"),
    c("fentanyl|hypnorm|fluanisone|medetomidine|domitor", "fentanyl_or_medetomidine"),
    c("chlorpromazine|droperidol|diazepam|midazolam",      "other_injectable"),
    # loose fallback, last among the anaesthetic rules so a named agent always wins first
    c("agent not specified|not specified|not stated|not reported|general an(a)?esthesia|^(nr|na|none|unclear|unspecified)?$", "not_reported")),
  strain = list(
    # A record naming two strains without saying which experiment used which is not evidence for either.
    c("not specified per experiment|not assigned to experiment|not specified per group", "ambiguous_two_strains"),
    c("wistar[- ]?kyoto|wky",                             "wistar_kyoto"),
    c("shr[- ]?sp|shrsp|stroke[- ]prone",                 "shr_stroke_prone"),
    c("shr|spontaneously hypertensive",                   "shr"),
    c("sprague|crl:cd\\(sd\\)|holtzman",                  "sprague_dawley"),
    c("wistar",                                           "wistar"),
    c("c57|c3h|b6",                                       "c57bl6"),
    c("balb",                                             "balb_c"),
    c("cd-?1|cd1|icr|cb-?17",                             "icr_cd1"),
    c("swiss|nmri|nd4",                                   "swiss_nmri"),
    c("long[- ]?evans",                                   "long_evans"),
    c("ddy",                                              "ddy"),
    c("f344|fischer|fisher|f-344",                        "fischer344"),
    c("129|sv-?129|svev",                                 "s129"),
    c("fvb",                                              "fvb"),
    c("kunming",                                          "kunming"),
    c("sjl|dba|akr|nzw|mrl",                              "other_inbred"),
    c("egfp|eyfp|gfp|transgenic|reporter|-cre\\b|knock",   "transgenic_line"),
    c("^(not[ _]reported|nr|na|none|not stated|unclear|unspecified)?$", "not_reported")),
  edema_correction = list(
    # Any description of a correction formula, an indirect method or a named method IS a correction.
    c("^no$|^none$|not corrected|without correction|uncorrected", "no"),
    c("^yes|corrected|correction|indirect|swanson|lin et al|belayev|formula|adjusted|normali[sz]ed|contralateral (minus|hemisphere)|non-?infarcted|%hlv|hemispheric loss", "yes"),
    c("^(not[ _]reported|nr|na|not stated|unclear|unspecified)?$", "not_reported")),
  filament_type_coating = list(
    # The field names the COATING; tip treatment (heat-blunted, rounded) is a separate property and is not a coating.
    c("poly-?l-?lysine|polylysine|pll",                   "poly_l_lysine"),
    c("teflon|ptfe",                                      "teflon"),
    # "silica" and "silica gel" are how several articles render silicone.
    c("silicon|silastic|xantopren|rubber[- ]coat|silica", "silicone"),
    c("wax|paraffin",                                     "wax"),
    # PI decision 2026-12-24: a Doccol filament is silicone-rubber coated - that is the product - so the
    # vendor name is evidence of the coating. Placed AFTER the explicit-coating rules above, so an article
    # that names a different coating (one says Teflon) keeps what it reports. The Chinese suppliers are left
    # as unspecified: the decision named Doccol, and two of those records say "coating not stated".
    c("doccol",                                           "silicone"),
    c("cinontech|sunbio|jialing|xinong|shadong|sha dong|beijing|commercial", "commercial_unspecified_coating"),
    c("uncoated|non-?coated|plain|bare|without coating",  "uncoated"),
    c("nylon|monofilament|suture|polyamide|thread|filament|prolene|ethilon", "unspecified_filament_no_coating_stated"),
    c("^(not[ _]reported|nr|na|none|not stated|unclear|unspecified)?$", "not_reported")),
  cbf_monitoring_laser_doppler = list(
    # Also free text, and it sits inside the pre-specified multivariable model: "yes (preliminary/intermittent)"
    # and "laser speckle contrast imaging" were fitted as their own levels, and "na" separately from "not_reported".
    c("^no$|^none$|not monitored|without",                "no"),
    c("speckle|laser doppler|^yes|monitored|ldf|flowmet", "yes"),
    c("^(not[ _]reported|nr|na|n/a|not stated|unclear|unspecified)?$", "not_reported")),
  neuro_score_scale = list(
    c("mnss|m-?nss|modified neurological severity",       "mNSS"),
    c("zea[- ]?longa|longa",                              "Longa"),
    c("bederson",                                         "Bederson"),
    c("garcia",                                           "Garcia"),
    c("clark",                                            "Clark"),
    c("menzies",                                          "Menzies"),
    c("nss\\b",                                           "NSS"),
    c("\\bnds\\b|neurological deficit score|neuroscore|neurological score|neurologic(al)? (deficit|function)", "unnamed_deficit_score"),
    c("hanging|wire|rotarod|corner|cylinder|adhesive|ebst|beam|grip",  "behavioural_test_not_a_deficit_scale"),
    c("\\d+\\s*-\\s*\\d+|point|tier|scale|composite",         "unnamed_point_scale"),
    c("^(not[ _]reported|nr|na|none|not stated|unclear|unspecified)?$", "not_reported"))
)

apply_rules <- function(x, rules) {
  v <- tolower(trimws(ifelse(is.na(x), "", as.character(x))))
  out <- rep(NA_character_, length(v))
  for (r in rules) out[is.na(out) & str_detect(v, r[1])] <- r[2]
  out[is.na(out)] <- "other"
  out
}

audit <- list()
for (f in names(RULES)) {
  h <- apply_rules(d[[f]], RULES[[f]])
  d[[paste0(f, "_h")]] <- h
  audit[[f]] <- tibble(field = f, original = ifelse(is.na(d[[f]]), "<NA>", as.character(d[[f]])), harmonised = h) %>%
    count(field, original, harmonised, name = "groups") %>% arrange(desc(groups))
}

# A mechanistically meaningful low-dimensional moderator: volatile anaesthetics are themselves neuroprotective,
# so the contrast that matters for infarct variability is the class, not the named drug.
d <- d %>% mutate(anaesthetic_class = case_when(
  anesthetic_agent_h %in% c("isoflurane", "halothane", "sevoflurane", "other_volatile") ~ "volatile",
  anesthetic_agent_h == "not_reported" ~ "not_reported",
  anesthetic_agent_h == "other" ~ "other",
  TRUE ~ "injectable"))

write_csv(bind_rows(audit), file.path(A, "moderator_harmonisation_audit.csv"))
write_csv(d, file.path(A, "analysis_dataset.csv"))

cat("harmonised columns added; originals kept. Distinct values before -> after:\n")
for (f in names(RULES))
  cat(sprintf("  %-24s %4d -> %2d\n", f, n_distinct(tolower(trimws(d[[f]]))), n_distinct(d[[paste0(f, "_h")]])))
cat(sprintf("  %-24s %4s -> %2d\n", "anaesthetic_class", "", n_distinct(d$anaesthetic_class)))
cat("\nanything that fell through to 'other' (check these):\n")
oth <- bind_rows(audit) %>% filter(harmonised == "other", groups > 0) %>% arrange(desc(groups))
if (nrow(oth) == 0) cat("  none\n") else {
  cat(sprintf("  %d distinct values, %d groups in total; top:\n", nrow(oth), sum(oth$groups)))
  print(as.data.frame(head(oth %>% select(field, original, groups), 15)), row.names = FALSE)
}
cat(sprintf("\naudit written: %s/moderator_harmonisation_audit.csv (%d rows)\n", A, nrow(bind_rows(audit))))
