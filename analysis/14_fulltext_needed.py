"""14_fulltext_needed.py
Phase 3 deliverables: screening_ta.csv (one row per sampled record with the final TA decision) and
fulltext_needed.csv (records advanced to full text, with open-access status from Europe PMC).
Open-access source: the Europe PMC search results of 2026-11-17 (isOpenAccess / inEPMC flags), matched by PMID.
Unpaywall is not queried here (it requires a contact e-mail; to be added with the PI's consent).
Run from the project root: python -I analysis/14_fulltext_needed.py
"""
import csv, glob, json

W = "data/processed/sr_main"
dec = json.load(open(f"{W}/decisions.json", encoding="utf-8"))
recs = {u["id"]: u for u in json.load(open(f"{W}/records.json", encoding="utf-8"))["unique"]}
sample = list(csv.DictReader(open("data/processed/sample_2000.csv", encoding="utf-8")))
# records.json follows the input order of sample_2000_for_screening.csv, i.e. sample order
ids = sorted(recs, key=lambda r: int(r[1:]))
assert len(ids) == len(sample)
epmc = {}
for f in sorted(glob.glob("data/processed/europepmc_records_*.csv"))[-1:]:
    for r in csv.DictReader(open(f, encoding="utf-8")):
        if r["pmid"] and r["pmid"] != "NA":
            epmc[r["pmid"]] = r

rows = []
for rid, s in zip(ids, sample):
    f = dec[rid]["final"]
    e = epmc.get(s["pmid"], {})
    rows.append({
        "screen_id": rid, "sample_id": s["sample_id"], "record_id": s["record_id"], "year": s["year"],
        "pmid": s["pmid"], "doi": s["doi"], "pmcid": s["pmcid"] if s["pmcid"] != "NA" else e.get("pmcid", ""),
        "title": s["title"], "sources": s["sources"],
        "ta_decision": f["d"], "ta_code": f["code"], "ta_why": f["why"], "ta_decided_by": f.get("by", ""),
        "epmc_open_access": e.get("is_open_access", ""), "epmc_full_text": e.get("in_epmc", ""),
    })
fields = list(rows[0])
with open("data/processed/screening_ta.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)
need = [r for r in rows if r["ta_decision"] in ("include", "unclear")]
for r in need:
    r["fulltext_route"] = "Europe PMC open access (automatic)" if r["epmc_open_access"] == "Y" else "PI to obtain (data/raw/pdfs/)"
with open("data/processed/fulltext_needed.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields + ["fulltext_route"]); w.writeheader(); w.writerows(need)
oa = sum(r["epmc_open_access"] == "Y" for r in need)
print(f"screened {len(rows)} | to full text {len(need)} | open access {oa} | PI to obtain {len(need) - oa}")
