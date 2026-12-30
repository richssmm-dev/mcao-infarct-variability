# 10_search_pubmed.R
# Phase 2 - final PubMed search (protocol v0.3, search_strategies.md v0.2: #1 AND #2 NOT #4, 2000-2025).
# Uses the E-utilities history server (esearch usehistory=y, then efetch in batches of 500, XML).
# Outputs:
#   data/raw/search_results/pubmed_<date>.xml.gz      raw PubMed XML (all batches concatenated)
#   data/raw/search_results/pubmed_<date>_query.json  query string, date, count, WebEnv info
#   data/processed/pubmed_records_<date>.csv          one row per record (parsed)
# Run from the project root: Rscript analysis/10_search_pubmed.R

suppressPackageStartupMessages({ library(httr2); library(xml2); library(dplyr); library(readr); library(purrr); library(jsonlite) })

run_date <- format(Sys.Date())
eutils <- "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
# RUN_DATE can be set to resume an interrupted run on a later day
run_date <- Sys.getenv("RUN_DATE", run_date)
out_dir <- sprintf("data/raw/search_results/pubmed_%s", run_date)
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

b1 <- '("middle cerebral artery occlusion"[tiab] OR MCAO[tiab] OR tMCAO[tiab] OR pMCAO[tiab] OR "focal cerebral ischemia"[tiab] OR "focal cerebral ischaemia"[tiab] OR "intraluminal filament"[tiab] OR "intraluminal suture"[tiab])'
b2 <- '(rat[tiab] OR rats[tiab] OR mouse[tiab] OR mice[tiab] OR rodent*[tiab] OR Rats[mh] OR Mice[mh] OR Rodentia[mh])'
b4 <- '(review[pt] OR systematic review[pt] OR meta-analysis[pt] OR comment[pt] OR editorial[pt])'
query <- sprintf("(%s AND %s NOT %s) AND 2000:2025[dp]", b1, b2, b4)

esearch <- function(term) {
  request(paste0(eutils, "esearch.fcgi")) |>
    req_body_form(db = "pubmed", term = term, usehistory = "y", retmax = 0, retmode = "json", tool = "mcao_variability_sr") |>
    req_retry(max_tries = 10, retry_on_failure = TRUE, backoff = function(i) min(60, 5 * i)) |> req_perform() |> resp_body_json()
}
parse_only <- Sys.getenv("PARSE_ONLY") == "1"  # re-parse an existing snapshot without querying PubMed
if (parse_only) {
  snap <- jsonlite::fromJSON(sprintf("data/raw/search_results/pubmed_%s_query.json", run_date))
  n_hits <- snap$hits; slice_log <- snap$hits_by_year_slice
} else {
n_hits <- as.integer(esearch(query)$esearchresult$count)
message("PubMed hits (whole period): ", n_hits)

# PubMed E-utilities return at most 10,000 records per search, so the query is run in year slices
# (each well under 10,000 records); duplicates across slices (records matching two [dp] years) are removed.
slices <- list(c(2000, 2009), c(2010, 2015), c(2016, 2020), c(2021, 2025))
slice_log <- list()
for (sl in slices) {
  term <- sprintf("(%s AND %s NOT %s) AND %d:%d[dp]", b1, b2, b4, sl[1], sl[2])
  es <- esearch(term)
  n <- as.integer(es$esearchresult$count)
  stopifnot(n < 10000)
  slice_log[[paste(sl, collapse = "-")]] <- n
  message("slice ", sl[1], "-", sl[2], ": ", n)
  for (st in seq(0, n - 1, by = 500)) {
    # one gzipped XML file per batch; existing batches are skipped, so an interrupted run can be resumed
    f <- file.path(out_dir, sprintf("%d-%d_%05d.xml.gz", sl[1], sl[2], st))
    if (file.exists(f) && file.size(f) > 1000) next
    resp <- request(paste0(eutils, "efetch.fcgi")) |>
      req_body_form(db = "pubmed", WebEnv = es$esearchresult$webenv, query_key = es$esearchresult$querykey,
                    retstart = st, retmax = 500, retmode = "xml", tool = "mcao_variability_sr") |>
      req_retry(max_tries = 10, retry_on_failure = TRUE, backoff = function(i) min(60, 5 * i)) |> req_timeout(180) |> req_perform()
    tmp <- paste0(f, ".part"); con <- gzfile(tmp, "w"); writeLines(resp_body_string(resp), con); close(con)
    file.rename(tmp, f)
    Sys.sleep(0.4)
  }
}

}  # end of live search/fetch (skipped when PARSE_ONLY=1)
# ---- parse -----------------------------------------------------------------
files <- sort(list.files(out_dir, "[.]xml[.]gz$", full.names = TRUE))
batches <- map(files, read_file)  # readr reads .gz transparently

parse_batch <- function(x) {
  doc <- read_xml(x)
  map_dfr(xml_find_all(doc, "//PubmedArticle"), function(a) {
    txt <- function(xp) { n <- xml_find_all(a, xp); if (length(n)) paste(xml_text(n), collapse = " ") else NA_character_ }
    ab <- xml_find_all(a, ".//Abstract/AbstractText")
    abstract <- if (length(ab)) paste(ifelse(is.na(xml_attr(ab, "Label")), "", paste0(xml_attr(ab, "Label"), ": ")), xml_text(ab), collapse = " ") else NA_character_
    au <- xml_find_all(a, ".//AuthorList/Author")
    first_author <- if (length(au)) paste(xml_text(xml_find_first(au[[1]], "LastName")), xml_text(xml_find_first(au[[1]], "Initials"))) else NA_character_
    tibble(
      pmid = txt(".//MedlineCitation/PMID"),
      doi = txt("./PubmedData/ArticleIdList/ArticleId[@IdType='doi']"),  # own IDs only (not reference list)
      pmcid = txt("./PubmedData/ArticleIdList/ArticleId[@IdType='pmc']"),
      title = txt(".//ArticleTitle"),
      abstract = abstract,
      year_print = txt(".//Article/Journal/JournalIssue/PubDate/Year"),
      medline_date = txt(".//Article/Journal/JournalIssue/PubDate/MedlineDate"),
      year_epub = txt(".//Article/ArticleDate[@DateType='Electronic']/Year"),
      journal = txt(".//Journal/ISOAbbreviation"),
      first_author = first_author,
      n_authors = length(au),
      pub_types = txt(".//PublicationTypeList/PublicationType"),
      language = txt(".//Language"),
      mesh = txt(".//MeshHeadingList/MeshHeading/DescriptorName")
    )
  })
}
rec <- map_dfr(batches, parse_batch) |>
  mutate(
    # single publication year per record (protocol item 8): earliest of journal issue year and electronic publication year
    year_issue = as.integer(coalesce(year_print, substr(medline_date, 1, 4))),
    year = pmin(year_issue, as.integer(year_epub), na.rm = TRUE),
    source = "PubMed", run_date = run_date
  ) |>
  distinct(pmid, .keep_all = TRUE)

stopifnot(nrow(rec) == n_hits)
write_csv(rec, sprintf("data/processed/pubmed_records_%s.csv", run_date))
write_json(list(source = "PubMed (NCBI E-utilities)", run_date = run_date, query = query, hits = n_hits,
                records_parsed = nrow(rec), hits_by_year_slice = slice_log,
                retrieval = "esearch usehistory + efetch XML, batches of 500, in year slices (10,000-record API limit)",
                year_rule = "earliest of journal issue year (or MedlineDate year) and electronic publication year"),
           sprintf("data/raw/search_results/pubmed_%s_query.json", run_date), auto_unbox = TRUE, pretty = TRUE)
message("Parsed: ", nrow(rec), " | year range: ", paste(range(rec$year, na.rm = TRUE), collapse = "-"),
        " | missing year: ", sum(is.na(rec$year)), " | with DOI: ", sum(!is.na(rec$doi)), " | with abstract: ", sum(!is.na(rec$abstract)))
