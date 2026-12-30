"""25_pmc_eutils_fulltext.py
Full texts from PMC through NCBI E-utilities (efetch db=pmc) for pending articles that have a PMCID but are
not in the Europe PMC open-access subset (e.g. NIH author manuscripts). PMC returns the body only when the
publisher allows it; front-matter-only records are skipped. Rendering reuses render() from 18_prepare_fulltexts.py.
Outputs: data/raw/fulltext_pmc/<screen_id>_<PMCID>.xml/.txt (git-ignored) and data/processed/fulltext_pmc_manifest.csv
"""
import csv, json, os, re, time, urllib.request, xml.etree.ElementTree as ET

src = open("analysis/18_prepare_fulltexts.py", encoding="utf-8").read()
exec(src[: src.index("\nman = []")])  # defines text_of, render, ... without running the Europe PMC download loop
OUT = "data/raw/fulltext_pmc"; os.makedirs(OUT, exist_ok=True)

have = {f[:-4] for d in ("data/raw/pdfs", "data/raw/pdfs_oa") for f in os.listdir(d)}
ids = {}
for r in csv.DictReader(open("data/processed/fulltext_needed.csv", encoding="utf-8")):
    if r["fulltext_route"] == "PI to obtain" and r["screen_id"] not in have and r["pmcid"] not in ("", "NA"):
        ids[r["screen_id"]] = r["pmcid"].replace("PMC", "")
if os.path.exists("data/processed/oa_groups.json"):  # PMCIDs found by Unpaywall
    for sid, pmc in json.load(open("data/processed/oa_groups.json"))["pmc"]:
        if sid not in have: ids.setdefault(sid, pmc.replace("PMC", ""))
if os.path.exists("data/processed/missing_doi_lookup.csv"):  # PMCIDs found for records without DOI (26_*.py)
    for r in csv.DictReader(open("data/processed/missing_doi_lookup.csv", encoding="utf-8")):
        if r["epmc_pmcid"] and r["screen_id"] not in have: ids.setdefault(r["screen_id"], r["epmc_pmcid"].replace("PMC", ""))
by_pmc = {v: k for k, v in ids.items()}
man, todo = [], sorted(by_pmc)
for i in range(0, len(todo), 20):
    chunk = todo[i: i + 20]
    url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={','.join(chunk)}&retmode=xml"
    for attempt in range(4):
        try:
            data = urllib.request.urlopen(url, timeout=120).read(); break
        except Exception:
            time.sleep(5 * (attempt + 1))
    else:
        continue
    root = ET.fromstring(data)
    for art in root.findall("article"):
        pmc = next((e.text for e in art.iter("article-id") if e.get("pub-id-type") in ("pmc", "pmcid", "pmcaid")), "") or ""
        pmc = re.sub(r"\D", "", pmc)
        sid = by_pmc.get(pmc)
        if not sid: continue
        txt = render(art)
        ok = art.find("body") is not None and len(txt) >= 5000
        if ok:
            base = f"{OUT}/{sid}_PMC{pmc}"
            open(base + ".xml", "wb").write(ET.tostring(art))
            open(base + ".txt", "w", encoding="utf-8").write(f"RECORD {sid} | PMC{pmc} | source: PMC E-utilities efetch\n\n{txt}\n\n=== END OF FULL TEXT ===\n")
        man.append({"screen_id": sid, "route": "pmc_eutils", "path": f"{OUT}/{sid}_PMC{pmc}.txt" if ok else "",
                    "status": "ok" if ok else "front_matter_only"})
    time.sleep(0.5)
with open("data/processed/fulltext_pmc_manifest.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "route", "path", "status"]); w.writeheader(); w.writerows(man)
print(f"PMCIDs queried: {len(todo)} | full text: {sum(m['status']=='ok' for m in man)} | front matter only: {sum(m['status']!='ok' for m in man)}")
