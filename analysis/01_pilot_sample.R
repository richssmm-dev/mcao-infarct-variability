# 01_pilot_sample.R
# Phase 1 pilot (protocol item 9.4).
#  - Universe A (main strategy, pm_C): #1 AND #2 AND #3 NOT #4, 2000-2025
#  - Universe F-minus-A (no outcome block): records in #1 AND #2 NOT #4 but not in A
#  - Draws 150 records from A and 100 from F-minus-A (simple random, fixed seed)
#  - Fetches PubMed metadata + abstract, and PMCID / open-access status from Europe PMC
# Outputs: data/processed/pilot_sample.csv, data/raw/search_results/01_pilot_universe_pmids_<date>.csv

suppressPackageStartupMessages({ library(httr2); library(xml2); library(dplyr); library(readr); library(purrr); library(jsonlite) })

set.seed(20261112)
run_date <- format(Sys.Date())
eutils <- "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

m  <- '("middle cerebral artery occlusion"[tiab] OR MCAO[tiab] OR tMCAO[tiab] OR pMCAO[tiab] OR "focal cerebral ischemia"[tiab] OR "focal cerebral ischaemia"[tiab] OR "intraluminal filament"[tiab] OR "intraluminal suture"[tiab])'
s  <- '(rat[tiab] OR rats[tiab] OR mouse[tiab] OR mice[tiab] OR rodent*[tiab] OR Rats[mh] OR Mice[mh] OR Rodentia[mh])'
o  <- '("infarct volume"[tiab] OR "infarct size"[tiab] OR "lesion volume"[tiab] OR "infarct area"[tiab] OR TTC[tiab] OR triphenyltetrazolium[tiab])'
nr <- 'NOT (review[pt] OR systematic review[pt] OR meta-analysis[pt] OR comment[pt] OR editorial[pt])'
qA <- paste(m, "AND", s, "AND", o, nr)
qF <- paste(m, "AND", s, nr)

esearch_ids <- function(term, from, to) {
  resp <- request(paste0(eutils, "esearch.fcgi")) |>
    req_body_form(db = "pubmed", term = paste0("(", term, ") AND ", from, ":", to, "[dp]"),
                  retmax = 9999, retmode = "json", tool = "mcao_variability_sr") |>
    req_retry(max_tries = 5) |> req_perform()
  Sys.sleep(0.5)
  r <- resp_body_json(resp)$esearchresult
  stopifnot(as.integer(r$count) <= 9999)
  unlist(r$idlist)
}

idsA <- esearch_ids(qA, 2000, 2025)
idsF <- c(esearch_ids(qF, 2000, 2012), esearch_ids(qF, 2013, 2019), esearch_ids(qF, 2020, 2025))
idsFminusA <- setdiff(unique(idsF), idsA)
message("Universe A: ", length(idsA), " | F: ", length(unique(idsF)), " | F minus A: ", length(idsFminusA))

write_csv(bind_rows(tibble(pmid = idsA, universe = "A"), tibble(pmid = idsFminusA, universe = "F_minus_A")) |> mutate(run_date = run_date),
          sprintf("data/raw/search_results/01_pilot_universe_pmids_%s.csv", run_date))

sample_df <- bind_rows(
  tibble(pmid = sample(sort(idsA), 150), universe = "A"),
  tibble(pmid = sample(sort(idsFminusA), 100), universe = "F_minus_A")
) |> mutate(pilot_id = sprintf("P%03d", row_number()))

# ---- PubMed metadata -------------------------------------------------------
efetch <- function(ids) {
  resp <- request(paste0(eutils, "efetch.fcgi")) |>
    req_body_form(db = "pubmed", id = paste(ids, collapse = ","), retmode = "xml", tool = "mcao_variability_sr") |>
    req_retry(max_tries = 5) |> req_perform()
  Sys.sleep(0.5)
  doc <- read_xml(resp_body_string(resp))
  map_dfr(xml_find_all(doc, "//PubmedArticle"), function(a) {
    txt <- function(xp) { n <- xml_find_all(a, xp); if (length(n)) paste(xml_text(n), collapse = " ") else NA_character_ }
    abs_nodes <- xml_find_all(a, ".//Abstract/AbstractText")
    abstract <- if (length(abs_nodes)) paste(ifelse(is.na(xml_attr(abs_nodes, "Label")), "", paste0(xml_attr(abs_nodes, "Label"), ": ")),
                                             xml_text(abs_nodes), collapse = " ") else NA_character_
    tibble(pmid = txt(".//MedlineCitation/PMID"),
           title = txt(".//ArticleTitle"),
           abstract = abstract,
           year = txt(".//Article/Journal/JournalIssue/PubDate/Year"),
           medline_date = txt(".//Article/Journal/JournalIssue/PubDate/MedlineDate"),
           journal = txt(".//Journal/ISOAbbreviation"),
           first_author = txt(".//AuthorList/Author[1]/LastName"),
           pub_types = txt(".//PublicationTypeList/PublicationType"),
           language = txt(".//Language"),
           doi = txt(".//ArticleIdList/ArticleId[@IdType='doi']"),
           pmcid = txt(".//ArticleIdList/ArticleId[@IdType='pmc']"))
  })
}
meta <- map_dfr(split(sample_df$pmid, ceiling(seq_along(sample_df$pmid) / 100)), efetch)
meta <- meta |> mutate(year = coalesce(year, substr(medline_date, 1, 4)))

# ---- Europe PMC open-access flag ------------------------------------------
epmc_oa <- function(pmid) {
  r <- request("https://www.ebi.ac.uk/europepmc/webservices/rest/search") |>
    req_url_query(query = paste0("EXT_ID:", pmid, " AND SRC:MED"), format = "json", resultType = "core") |>
    req_retry(max_tries = 5) |> req_perform() |> resp_body_json()
  Sys.sleep(0.2)
  x <- r$resultList$result
  if (!length(x)) return(tibble(pmid = pmid, epmc_pmcid = NA, epmc_is_oa = NA, epmc_has_fulltext_xml = NA))
  x <- x[[1]]
  tibble(pmid = pmid, epmc_pmcid = x$pmcid %||% NA, epmc_is_oa = x$isOpenAccess %||% NA,
         epmc_has_fulltext_xml = x$inEPMC %||% NA)
}
oa <- map_dfr(sample_df$pmid, epmc_oa)

out <- sample_df |> left_join(meta, by = "pmid") |> left_join(oa, by = "pmid") |>
  mutate(seed = 20261112, run_date = run_date)
write_csv(out, "data/processed/pilot_sample.csv")
message("Pilot sample written: ", nrow(out), " records; with PMC full text: ", sum(out$epmc_has_fulltext_xml == "Y", na.rm = TRUE))
