"""19_fix_article_ids.py
Correction (2026-11-25): the first PubMed parse took DOI/PMCID from the whole record, including the reference list,
so 3,323 records got several DOIs and 6,495 several PMCIDs. 10_search_pubmed.R now reads only the article's own IDs.
This script patches DOI/PMCID in the sample files by PMID (record_ids, sample and screening decisions unchanged),
reports duplicate DOIs inside the sample, and rebuilds the full-text routes and the PI retrieval list.
"""
import csv, glob, os, collections

pm = {r["pmid"]: r for r in csv.DictReader(open(sorted(glob.glob("data/processed/pubmed_records_*.csv"))[-1], encoding="utf-8"))}
ep = {}
for r in csv.DictReader(open(sorted(glob.glob("data/processed/europepmc_records_*.csv"))[-1], encoding="utf-8")):
    if r["pmid"] not in ("", "NA"): ep[r["pmid"]] = r

def fix(row):
    p, e = pm.get(row.get("pmid", "")), ep.get(row.get("pmid", ""))
    if p or e:
        # prefer a single-valued PubMed ID (fixed parser); otherwise Europe PMC's ID for the same PMID
        pd, ed = (p or {}).get("doi", ""), (e or {}).get("doi", "")
        doi = pd if pd not in ("", "NA") and " " not in pd else (ed if ed not in ("", "NA") else "")
        row["doi"] = doi.lower()
        if "pmcid" in row:
            pp, epc = (p or {}).get("pmcid", ""), (e or {}).get("pmcid", "")
            row["pmcid"] = pp if pp not in ("", "NA") and " " not in pp else (epc if epc not in ("", "NA") else "")
    elif " " in (row.get("doi") or ""):
        row["doi"] = row["doi"].split()[0]
    return row

def patch(path):
    rows = [fix(r) for r in csv.DictReader(open(path, encoding="utf-8"))]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows

sample = patch("data/processed/sample_2000.csv")
patch("data/processed/screening_ta.csv")
need = patch("data/processed/fulltext_needed.csv")

d = collections.Counter(r["doi"] for r in sample if r["doi"] and r["doi"] != "NA")
dups = {k: v for k, v in d.items() if v > 1}
print("sample records with multi-DOI left:", sum(1 for r in sample if " " in r["doi"]), "| duplicate DOIs inside sample:", len(dups))
if dups:
    with open("data/processed/sample_duplicate_dois.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["doi", "record_id", "sample_id", "title"])
        for r in sample:
            if r["doi"] in dups: w.writerow([r["doi"], r["record_id"], r["sample_id"], r["title"]])

# rebuild full-text routes
pdf = {f[:-4] for f in os.listdir("data/raw/pdfs_oa") if f.endswith(".pdf")}
zot = {f[:-4] for f in os.listdir("data/raw/pdfs") if f.endswith(".pdf")}
up = {r["screen_id"]: r for r in csv.DictReader(open("data/processed/unpaywall_oa.csv", encoding="utf-8"))}
for r in need:
    r["fulltext_route"] = ("Europe PMC XML (automatic)" if r["epmc_open_access"] == "Y" else
                           "OA PDF downloaded (data/raw/pdfs_oa)" if r["screen_id"] in pdf else
                           "PI PDF via Zotero (data/raw/pdfs)" if r["screen_id"] in zot else "PI to obtain")
    r["unpaywall_landing"] = up.get(r["screen_id"], {}).get("landing_url", "")
with open("data/processed/fulltext_needed.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(need[0])); w.writeheader(); w.writerows(need)
pi = sorted((r for r in need if r["fulltext_route"] == "PI to obtain"), key=lambda r: r["screen_id"])
with open("data/processed/fulltext_to_obtain_PI.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh); w.writerow(["save_as", "doi", "pmid", "year", "title", "open_access_page_if_any"])
    for r in pi: w.writerow([r["screen_id"] + ".pdf", r["doi"], r["pmid"], r["year"], r["title"], r["unpaywall_landing"]])
with open("data/processed/fulltext_to_obtain_PI.ris", "w", encoding="utf-8") as f:
    for r in pi:
        f.write("TY  - JOUR\nTI  - %s\nPY  - %s\n" % (r["title"], r["year"]))
        if r["doi"]: f.write("DO  - %s\n" % r["doi"])
        if r["pmid"] not in ("", "NA"): f.write("AN  - PMID:%s\n" % r["pmid"])
        f.write("CN  - %s\nN1  - save as %s.pdf\nER  - \n\n" % (r["screen_id"], r["screen_id"]))
print("routes:", collections.Counter(r["fulltext_route"] for r in need))
