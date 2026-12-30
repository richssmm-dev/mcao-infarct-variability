# 11_search_europepmc.R
# Phase 2 - final Europe PMC search (search_strategies.md v0.2, section 2). Catches records outside MEDLINE
# (preprints, AGRICOLA, Chinese Biological Abstracts, etc.). Europe PMC REST search, resultType=core, cursorMark paging.
# Outputs:
#   data/raw/search_results/europepmc_<date>.jsonl.gz      raw JSON, one result object per line
#   data/raw/search_results/europepmc_<date>_query.json    query, date, hit count
#   data/processed/europepmc_records_<date>.csv            one row per record (parsed)
# Run from the project root: Rscript analysis/11_search_europepmc.R

suppressPackageStartupMessages({ library(httr2); library(dplyr); library(readr); library(purrr); library(jsonlite) })

run_date <- format(Sys.Date())
query <- paste(
  '(TITLE_ABS:("middle cerebral artery occlusion" OR MCAO OR tMCAO OR pMCAO OR "focal cerebral ischemia"',
  'OR "focal cerebral ischaemia" OR "intraluminal filament" OR "intraluminal suture"))',
  'AND (TITLE_ABS:(rat OR rats OR mouse OR mice OR rodent*))',
  'AND PUB_YEAR:[2000 TO 2025]',
  'AND NOT PUB_TYPE:"review"')

out_raw <- sprintf("data/raw/search_results/europepmc_%s.jsonl.gz", run_date)
con <- gzfile(paste0(out_raw, ".part"), "w")
cursor <- "*"; n_hits <- NA; got <- 0
repeat {
  r <- request("https://www.ebi.ac.uk/europepmc/webservices/rest/search") |>
    req_url_query(query = query, format = "json", resultType = "core", pageSize = 1000, cursorMark = cursor) |>
    req_retry(max_tries = 10, retry_on_failure = TRUE, backoff = function(i) min(60, 5 * i)) |> req_timeout(180) |> req_perform() |> resp_body_json()
  if (is.na(n_hits)) { n_hits <- r$hitCount; message("Europe PMC hits: ", n_hits) }
  res <- r$resultList$result
  if (!length(res)) break
  writeLines(map_chr(res, ~ toJSON(.x, auto_unbox = TRUE, null = "null")), con)
  got <- got + length(res)
  message("fetched ", got, " / ", n_hits)
  if (identical(r$nextCursorMark, cursor) || is.null(r$nextCursorMark)) break
  cursor <- r$nextCursorMark
  Sys.sleep(0.3)
}
close(con); file.rename(paste0(out_raw, ".part"), out_raw)

g <- function(x, ...) { for (k in list(...)) { if (is.null(x)) return(NA_character_); x <- x[[k]] }; if (is.null(x)) NA_character_ else as.character(x) }
lines <- readLines(out_raw, warn = FALSE, encoding = "UTF-8")
rec <- map_dfr(lines, function(l) {
  x <- fromJSON(l, simplifyVector = FALSE)
  pt <- x$pubTypeList$pubType
  tibble(
    epmc_id = g(x, "id"), epmc_source = g(x, "source"),
    pmid = g(x, "pmid"), pmcid = g(x, "pmcid"), doi = g(x, "doi"),
    title = g(x, "title"), abstract = g(x, "abstractText"),
    year = suppressWarnings(as.integer(g(x, "pubYear"))),
    first_publication_date = g(x, "firstPublicationDate"),
    journal = coalesce(g(x, "journalInfo", "journal", "isoabbreviation"), g(x, "journalInfo", "journal", "title"), g(x, "bookOrReportDetails", "publisher")),
    first_author = g(x, "authorString"),
    pub_types = if (length(pt)) paste(unlist(pt), collapse = "; ") else NA_character_,
    language = g(x, "language"),
    is_open_access = g(x, "isOpenAccess"), in_epmc = g(x, "inEPMC")
  )
}) |>
  mutate(first_author = sub(",.*$", "", first_author),
         is_preprint = epmc_source == "PPR",
         source = "Europe PMC", run_date = run_date) |>
  distinct(epmc_source, epmc_id, .keep_all = TRUE)

write_csv(rec, sprintf("data/processed/europepmc_records_%s.csv", run_date))
write_json(list(source = "Europe PMC REST search (resultType=core)", run_date = run_date, query = query,
                hits = n_hits, records_parsed = nrow(rec),
                by_source = as.list(table(rec$epmc_source))),
           sprintf("data/raw/search_results/europepmc_%s_query.json", run_date), auto_unbox = TRUE, pretty = TRUE)
message("Parsed: ", nrow(rec), " | by source: ", paste(names(table(rec$epmc_source)), table(rec$epmc_source), collapse = ", "),
        " | without PMID: ", sum(is.na(rec$pmid)), " | preprints: ", sum(rec$is_preprint))
