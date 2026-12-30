"""26_lookup_missing_doi.py
For pending full texts whose record has no DOI: look up DOI / PMCID / open full-text links through open APIs
(Europe PMC REST by PMID or exact title; Crossref by title + year). A match is accepted only when the normalised
title is identical (no fuzzy matching), so no identifier is assigned on a guess.
Output: data/processed/missing_doi_lookup.csv (screen_id, pmid, title, epmc_pmcid, epmc_doi, crossref_doi, oa_urls)
"""
import csv, json, os, re, time, urllib.parse, urllib.request

norm = lambda t: re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()
UA = {"User-Agent": "mcao-sr-fulltext-lookup/1.0"}
def get(url):
    for a in range(4):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())
        except Exception:
            time.sleep(3 * (a + 1))
    return {}

have = {f[:-4] for d in ("data/raw/pdfs", "data/raw/pdfs_oa") for f in os.listdir(d)}
if os.path.exists("data/processed/fulltext_pmc_manifest.csv"):
    have |= {r["screen_id"] for r in csv.DictReader(open("data/processed/fulltext_pmc_manifest.csv", encoding="utf-8")) if r["status"] == "ok"}
rows = [r for r in csv.DictReader(open("data/processed/fulltext_needed.csv", encoding="utf-8"))
        if r["fulltext_route"] == "PI to obtain" and r["screen_id"] not in have and r["doi"] in ("", "NA")]
out = []
for r in rows:
    t = norm(r["title"]); rec = {"screen_id": r["screen_id"], "pmid": r["pmid"], "year": r["year"], "title": r["title"],
                                 "epmc_pmcid": "", "epmc_doi": "", "crossref_doi": "", "oa_urls": ""}
    q = f"EXT_ID:{r['pmid']} AND SRC:MED" if r["pmid"] not in ("", "NA") else f'TITLE:"{r["title"][:200]}"'
    js = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(
        {"query": q, "format": "json", "resultType": "core", "pageSize": 5}))
    for h in js.get("resultList", {}).get("result", []):
        if r["pmid"] not in ("", "NA") and h.get("pmid") == r["pmid"] or norm(h.get("title")) == t:
            rec["epmc_pmcid"] = h.get("pmcid", ""); rec["epmc_doi"] = h.get("doi", "")
            urls = [u.get("url") for u in h.get("fullTextUrlList", {}).get("fullTextUrl", []) if u.get("availabilityCode") in ("OA", "F")]
            rec["oa_urls"] = " ".join(u for u in urls if u); break
    if not rec["epmc_doi"]:
        js = get("https://api.crossref.org/works?" + urllib.parse.urlencode({"query.bibliographic": r["title"][:250], "rows": 5,
                                                                             "filter": f"from-pub-date:{r['year']},until-pub-date:{r['year']}" if r["year"].isdigit() else ""}))
        for it in js.get("message", {}).get("items", []):
            if any(norm(x) == t for x in it.get("title", [])):
                rec["crossref_doi"] = it.get("DOI", "").lower(); break
    out.append(rec); time.sleep(0.3)
with open("data/processed/missing_doi_lookup.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(f"records: {len(out)} | PMCID: {sum(bool(x['epmc_pmcid']) for x in out)} | DOI (EPMC): {sum(bool(x['epmc_doi']) for x in out)} | "
      f"DOI (Crossref): {sum(bool(x['crossref_doi']) for x in out)} | open links: {sum(bool(x['oa_urls']) for x in out)}")
