# 12_deduplicate.R
# Phase 2 - merge all search sources and remove duplicates; PRISMA 2020 identification counts.
#
# Inputs (latest file of each kind is used):
#   data/processed/pubmed_records_<date>.csv        (10_search_pubmed.R)
#   data/processed/europepmc_records_<date>.csv     (11_search_europepmc.R)
#   data/raw/search_results/embase_*.ris            (PI export, optional)
#   data/raw/search_results/wos_*.ris | wos_*.txt   (PI export, optional; .txt = WoS tab-delimited)
#   data/raw/search_results/scopus_*.ris | scopus_*.csv (PI export, optional)
#
# Rules (protocol item 9.1):
#   1. Same PMID -> duplicate.
#   2. Same normalised DOI -> duplicate, only if titles are compatible (token Jaccard >= 0.5), guarding against
#      DOI errors in exports.
#   3. Same normalised title and publication years within 1 year -> duplicate.
#   4. Near-identical titles (token Jaccard >= 0.9, years within 1, same first-author surname when both known)
#      are NOT merged automatically: listed in possible_duplicates_for_review.csv for the PI.
#   Merged record fields come from the best source in this order: PubMed > Europe PMC > Embase > Scopus > WoS.
#
# Outputs:
#   data/processed/records_deduplicated.csv         one row per unique record (record_id R000001...)
#   data/processed/duplicate_groups.csv             every merged group with the rule that linked it
#   data/processed/possible_duplicates_for_review.csv
#   reports/02_prisma_counts.json
# Run from the project root: Rscript analysis/12_deduplicate.R

suppressPackageStartupMessages({ library(dplyr); library(readr); library(purrr); library(stringr); library(tidyr); library(jsonlite) })
set.seed(20261113)

latest <- function(pattern, dir = "data/processed") { f <- sort(list.files(dir, pattern, full.names = TRUE)); if (length(f)) tail(f, 1) else NA }
SRC_ORDER <- c("PubMed", "Europe PMC", "Embase", "Scopus", "Web of Science")
# terms of search block #1 (search_strategies.md), as a case-insensitive regular expression
MODEL_RE <- "middle cerebral artery occlusion|\\b[tp]?mcao\\b|focal cerebral ischa?emia|intraluminal (filament|suture)"

# ---- readers ---------------------------------------------------------------
std <- function(df, source) {
  need <- c("source_id", "pmid", "doi", "pmcid", "title", "abstract", "year", "journal", "first_author", "pub_types", "language", "is_preprint")
  for (n in need) if (!n %in% names(df)) df[[n]] <- NA
  df |> mutate(source = source, across(c(source_id, pmid, doi, pmcid, title, abstract, journal, first_author, pub_types, language), as.character),
               year = suppressWarnings(as.integer(year)), is_preprint = as.logical(is_preprint)) |>
    select(source, all_of(need))
}

read_ris <- function(path) {
  l <- readLines(path, warn = FALSE, encoding = "UTF-8")
  l <- sub("^﻿", "", l)  # strip byte-order mark
  # vectorised parse: lines without a tag continue the previous tag (multi-line abstracts in WoS)
  is_tag <- grepl("^[A-Z][A-Z0-9]  -", l)
  owner <- cummax(ifelse(is_tag, seq_along(l), 0L))
  keep <- owner > 0 & nzchar(trimws(l))
  tag <- substr(l[owner[keep]], 1, 2)
  val <- ifelse(is_tag[keep], sub("^[A-Z][A-Z0-9]  - ?", "", l[keep]), trimws(l[keep]))
  is_er <- tag == "ER" & is_tag[keep]
  rec <- cumsum(c(0L, head(is_er, -1)))          # record number; increments after each ER line
  wanted <- c("TY", "M3", "TI", "T1", "AB", "N2", "PY", "Y1", "DA", "DO", "AN", "U2", "ID", "C5", "N1",
              "JO", "J2", "T2", "JF", "AU", "A1", "LA")
  d <- tibble(rec, tag, val, line_is_tag = is_tag[keep]) |> filter(!is_er, tag %in% wanted)
  first_v <- d |> filter(line_is_tag) |> group_by(rec, tag) |> summarise(v = first(val), .groups = "drop") |>
    pivot_wider(names_from = tag, values_from = v)
  joined_v <- d |> filter(tag %in% c("TI", "T1", "AB", "N2", "N1")) |> group_by(rec, tag) |>
    summarise(v = paste(val, collapse = " "), .groups = "drop") |>
    pivot_wider(names_from = tag, values_from = v, names_prefix = "all_")
  x <- full_join(first_v, joined_v, by = "rec")
  col <- function(...) { for (n in c(...)) if (n %in% names(x)) return(x[[n]]); rep(NA_character_, nrow(x)) }
  co <- function(...) { v <- rep(NA_character_, nrow(x)); for (n in c(...)) v <- coalesce(v, col(n)); v }
  note <- col("all_N1")
  tibble(
    # AN = WoS accession, U2 = Embase accession (L-number); Scopus EID is in N1
    source_id = coalesce(co("AN", "U2", "ID"), str_extract(note, "2-s2[.]0-[0-9]+")),
    # Embase stores the PMID in C5; other exports may mention it in N1
    pmid = coalesce(ifelse(grepl("^[0-9]{6,9}$", col("C5")), col("C5"), NA_character_),
                    str_extract(note, "(?<=PMID[: ]{1,2})[0-9]{6,9}")),
    doi = co("DO"),                                 # first DO line only (WoS sometimes repeats it)
    title = co("all_TI", "all_T1"), abstract = co("all_AB", "all_N2"),
    year = substr(co("PY", "Y1", "DA"), 1, 4), journal = co("JO", "J2", "T2", "JF"),
    first_author = co("AU", "A1"),
    pub_types = paste(co("TY"), co("M3"), sep = "; "), language = co("LA"), is_preprint = FALSE
  )
}

read_scopus_csv <- function(path) {
  d <- read_csv(path, show_col_types = FALSE, guess_max = 10000)
  pick <- function(...) { for (n in c(...)) if (n %in% names(d)) return(as.character(d[[n]])); rep(NA_character_, nrow(d)) }
  tibble(source_id = pick("EID"), pmid = pick("PubMed ID"), doi = pick("DOI"), title = pick("Title"),
         abstract = pick("Abstract"), year = pick("Year"), journal = pick("Source title"),
         first_author = sub(";.*$", "", pick("Authors")), pub_types = pick("Document Type"),
         language = pick("Language of Original Document"), is_preprint = FALSE)
}

read_wos_txt <- function(path) {
  d <- read_tsv(path, show_col_types = FALSE, quote = "", guess_max = 10000)
  pick <- function(...) { for (n in c(...)) if (n %in% names(d)) return(as.character(d[[n]])); rep(NA_character_, nrow(d)) }
  tibble(source_id = pick("UT"), pmid = pick("PM"), doi = pick("DI"), title = pick("TI"), abstract = pick("AB"),
         year = pick("PY"), journal = pick("SO"), first_author = sub(";.*$", "", pick("AU")),
         pub_types = pick("DT"), language = pick("LA"), is_preprint = FALSE)
}

src <- list()
f <- latest("^pubmed_records_.*\\.csv$")
if (!is.na(f)) src$PubMed <- read_csv(f, show_col_types = FALSE, col_types = cols(.default = "c")) |>
  mutate(source_id = pmid, is_preprint = FALSE) |> std("PubMed")
f <- latest("^europepmc_records_.*\\.csv$")
if (!is.na(f)) src$`Europe PMC` <- read_csv(f, show_col_types = FALSE, col_types = cols(.default = "c")) |>
  mutate(source_id = paste0(epmc_source, ":", epmc_id)) |> std("Europe PMC")
raw_dir <- "data/raw/search_results"
# file names as exported by the PI (e.g. embase0.ris, "wos (3).ris", scopus.ris); byte-identical files are read once
seen_md5 <- character(); skipped_identical <- character()
read_once <- function(p, reader) {
  h <- unname(tools::md5sum(p))
  if (h %in% seen_md5) { skipped_identical <<- c(skipped_identical, basename(p)); return(NULL) }
  seen_md5 <<- c(seen_md5, h); message("reading ", basename(p)); reader(p)
}
lf <- function(pat) sort(list.files(raw_dir, pat, full.names = TRUE, ignore.case = TRUE))
add <- function(name, df) if (!is.null(df)) src[[name]] <<- bind_rows(src[[name]], std(df, name))
for (p in lf("^embase.*[.]ris$")) add("Embase", read_once(p, read_ris))
for (p in lf("^scopus.*[.]ris$")) add("Scopus", read_once(p, read_ris))
for (p in lf("^scopus.*[.]csv$")) add("Scopus", read_once(p, read_scopus_csv))
for (p in lf("^wos.*[.]ris$")) add("Web of Science", read_once(p, read_ris))
for (p in lf("^wos.*[.]txt$")) add("Web of Science", read_once(p, read_wos_txt))
if (length(skipped_identical)) message("Identical files skipped: ", paste(skipped_identical, collapse = ", "))

all <- bind_rows(src) |> mutate(row = row_number())
identified <- all |> count(source, name = "records_identified")

# ---- normalisation ---------------------------------------------------------
norm_doi <- function(x) { x <- tolower(trimws(x)); x <- sub("^https?://(dx\\.)?doi\\.org/", "", x); x <- sub("^doi:\\s*", "", x); ifelse(x == "" | is.na(x), NA, x) }
norm_title <- function(x) { x <- tolower(x); x <- gsub("<[^>]+>", " ", x); x <- iconv(x, to = "ASCII//TRANSLIT", sub = ""); x <- gsub("[^a-z0-9 ]", " ", x); x <- gsub("\\s+", " ", trimws(x)); ifelse(x == "", NA, x) }
surname <- function(x) { x <- tolower(iconv(x, to = "ASCII//TRANSLIT", sub = "")); x <- sub("[ ,].*$", "", trimws(x)); ifelse(x == "" | is.na(x), NA, x) }
tok_jacc <- function(a, b) { if (is.na(a) || is.na(b)) return(0); ta <- unique(strsplit(a, " ")[[1]]); tb <- unique(strsplit(b, " ")[[1]]); length(intersect(ta, tb)) / length(union(ta, tb)) }

all <- all |> mutate(doi_n = norm_doi(doi), title_n = norm_title(title), au_n = surname(first_author),
                     pmid = ifelse(grepl("^\\d+$", pmid), pmid, NA))

# ---- union-find ------------------------------------------------------------
parent <- seq_len(nrow(all))
find <- function(i) { while (parent[i] != i) { parent[i] <<- parent[parent[i]]; i <- parent[i] }; i }
links <- list()
unite <- function(i, j, rule) { a <- find(i); b <- find(j); if (a != b) { parent[max(a, b)] <<- min(a, b) }; links[[length(links) + 1]] <<- c(i, j, rule) }

link_by <- function(key, rule, guard = NULL) {
  grp <- split(all$row[!is.na(all[[key]])], all[[key]][!is.na(all[[key]])])
  for (g in grp[lengths(grp) > 1]) {
    for (k in g[-1]) {
      ok <- is.null(guard) || guard(g[1], k)
      if (ok) unite(g[1], k, rule)
    }
  }
}
link_by("pmid", "pmid")
link_by("doi_n", "doi", guard = function(i, j) tok_jacc(all$title_n[i], all$title_n[j]) >= 0.5)
# exact title + year within 1
tg <- all |> filter(!is.na(title_n)) |> group_by(title_n) |> filter(n() > 1) |> summarise(rows = list(row), .groups = "drop")
for (r in tg$rows) for (k in r[-1]) {
  y1 <- all$year[r[1]]; y2 <- all$year[k]
  if (is.na(y1) || is.na(y2) || abs(y1 - y2) <= 1) unite(r[1], k, "title_year")
}
all$grp <- vapply(all$row, find, integer(1))

# ---- possible duplicates (not merged): near-identical titles within blocks of the first 3 words -------------
cand <- all |> distinct(grp, .keep_all = TRUE) |> filter(!is.na(title_n)) |>
  mutate(block = word(title_n, 1, 3)) |> filter(!is.na(block))
poss <- cand |> group_by(block) |> filter(n() > 1, n() < 200) |> group_modify(function(d, k) {
  out <- list()
  if (nrow(d) < 2) return(tibble())
  for (i in 1:(nrow(d) - 1)) for (j in (i + 1):nrow(d)) {
    if (!is.na(d$year[i]) && !is.na(d$year[j]) && abs(d$year[i] - d$year[j]) > 1) next
    if (!is.na(d$au_n[i]) && !is.na(d$au_n[j]) && d$au_n[i] != d$au_n[j]) next
    s <- tok_jacc(d$title_n[i], d$title_n[j])
    if (s >= 0.9) out[[length(out) + 1]] <- tibble(grp_a = d$grp[i], grp_b = d$grp[j], jaccard = round(s, 3),
                                                   title_a = d$title[i], title_b = d$title[j], year_a = d$year[i], year_b = d$year[j],
                                                   source_a = d$source[i], source_b = d$source[j])
  }
  bind_rows(out)
}) |> ungroup()

# ---- merge -----------------------------------------------------------------
pick_best <- function(d, col) { v <- d[[col]][order(match(d$source, SRC_ORDER))]; v <- v[!is.na(v) & v != ""]; if (length(v)) v[1] else NA }
merged <- all |> group_by(grp) |> group_modify(function(d, k) tibble(
  sources = paste(sort(unique(d$source)), collapse = "; "),
  n_source_records = nrow(d),
  pmid = pick_best(d, "pmid"), doi = pick_best(d, "doi_n"), pmcid = pick_best(d, "pmcid"),
  title = pick_best(d, "title"), abstract = pick_best(d, "abstract"),
  year = { y <- d$year[order(match(d$source, SRC_ORDER))]; y <- y[!is.na(y)]; if (length(y)) y[1] else NA_integer_ },
  journal = pick_best(d, "journal"), first_author = pick_best(d, "first_author"),
  pub_types = pick_best(d, "pub_types"), language = pick_best(d, "language"),
  is_preprint = all(d$is_preprint %in% TRUE)
)) |> ungroup() |>
  arrange(year, pmid, doi, title) |>
  mutate(record_id = sprintf("R%06d", row_number()),
         in_year_range = !is.na(year) & year >= 2000 & year <= 2025,
         # Harmonised title/abstract rule (protocol amendment, PI 2026-11-20): records found only in Embase,
         # Scopus or WoS enter the universe only if the title or abstract contains a term of the model block (#1),
         # as the PubMed and Europe PMC strategies already require. Indexing-only matches (Emtree, KeyWords Plus,
         # Scopus index terms) are removed as "records removed by automated title/abstract criterion".
         in_pubmed_epmc = grepl("PubMed|Europe PMC", sources),
         model_term_tiab = grepl(MODEL_RE, paste(title, ifelse(is.na(abstract), "", abstract)), ignore.case = TRUE, perl = TRUE),
         passes_tiab_rule = in_pubmed_epmc | model_term_tiab,
         sampling_universe = in_year_range & !is_preprint & passes_tiab_rule)

dup_groups <- all |> filter(grp %in% merged$grp[merged$n_source_records > 1]) |>
  left_join(merged |> select(grp, record_id), by = "grp") |>
  select(record_id, source, source_id, pmid, doi, year, title) |> arrange(record_id, source)
rule_log <- if (length(links)) as_tibble(do.call(rbind, links), .name_repair = ~ c("row_a", "row_b", "rule")) |> count(rule, name = "links") else tibble(rule = character(), links = integer())

out_dedup <- merged |> select(record_id, everything(), -grp)
write_csv(out_dedup, "data/processed/records_deduplicated.csv")
write_csv(out_dedup, "data/processed/records_deduplicated.csv.gz")  # versioned copy (the .csv is git-ignored)
write_csv(dup_groups, "data/processed/duplicate_groups.csv")
write_csv(poss |> left_join(merged |> select(grp, record_id_a = record_id), by = c("grp_a" = "grp")) |>
            left_join(merged |> select(grp, record_id_b = record_id), by = c("grp_b" = "grp")) |>
            select(record_id_a, record_id_b, jaccard, year_a, year_b, source_a, source_b, title_a, title_b),
          "data/processed/possible_duplicates_for_review.csv")

counts <- list(
  run_date = format(Sys.Date()),
  identification = list(
    records_identified_by_source = setNames(as.list(identified$records_identified), identified$source),
    records_identified_total = nrow(all),
    duplicate_records_removed = nrow(all) - nrow(merged),
    duplicate_links_by_rule = setNames(as.list(rule_log$links), rule_log$rule),
    unique_records = nrow(merged),
    possible_duplicates_flagged_for_review = nrow(poss)
  ),
  universe = list(
    outside_2000_2025 = sum(!merged$in_year_range),
    preprints_set_aside = sum(merged$is_preprint & merged$in_year_range),
    removed_automated_tiab_rule = sum(merged$in_year_range & !merged$is_preprint & !merged$passes_tiab_rule),
    sampling_universe = sum(merged$sampling_universe),
    by_year = as.list(table(merged$year[merged$sampling_universe]))
  ),
  sources_not_yet_included = setdiff(SRC_ORDER, names(src)),
  identical_files_skipped = skipped_identical
)
write_json(counts, "reports/02_prisma_counts.json", auto_unbox = TRUE, pretty = TRUE)
print(str(counts[c("identification", "universe")], max.level = 2))
