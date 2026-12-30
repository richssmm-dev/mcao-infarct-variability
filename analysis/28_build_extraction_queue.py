"""28_build_extraction_queue.py
Builds the full-text extraction queue (protocol item 10; dual independent extraction E1/E2) from the records of
full texts obtained, never from a folder glob alone:
  - Europe PMC XML text  (data/processed/fulltext_manifest.csv, route epmc_xml, status ok)
  - PMC text             (data/processed/fulltext_pmc_manifest.csv, status ok)
  - PDF                  data/raw/pdfs/<screen_id>.pdf or data/raw/pdfs_oa/<screen_id>.pdf, screen_id in fulltext_needed.csv
Text files are preferred over PDFs (tables come as rows). Order of work:
  set "main"        stratum A + stratum B selected in fulltext_two_phase.csv (main analysis)
  set "sensitivity" stratum B obtained outside the random subsample (unweighted sensitivity analysis only)
Outputs: data/processed/extraction/queue_v2.json  {"main": [...], "sensitivity": [...]}, each item
         {screen_id, stratum, file, pages, out_E1, out_E2}; batches of N items per pass in batches_v2.json.
Results already present (E1_/E2_<screen_id>.json) are skipped.
Run: python analysis/28_build_extraction_queue.py [--batch 8]
"""
import csv, glob, json, os, sys
import pymupdf

ROOT = os.path.abspath(".").replace("\\", "/")
RES = "data/processed/extraction/results"
B = int(sys.argv[sys.argv.index("--batch") + 1]) if "--batch" in sys.argv else 8

need = {r["screen_id"] for r in csv.DictReader(open("data/processed/fulltext_needed.csv", encoding="utf-8"))}
tp = {r["screen_id"]: r for r in csv.DictReader(open("data/processed/fulltext_two_phase.csv", encoding="utf-8"))}
jf = {r["screen_id"] for r in csv.DictReader(open("data/processed/journal_filter_excluded.csv", encoding="utf-8"))}

files = {}
for r in csv.DictReader(open("data/processed/fulltext_manifest.csv", encoding="utf-8")):
    if r["status"] == "ok" and r["route"] == "epmc_xml" and r["path"].endswith(".txt") and os.path.exists(r["path"]):
        files[r["screen_id"]] = r["path"]
for r in csv.DictReader(open("data/processed/fulltext_pmc_manifest.csv", encoding="utf-8")):
    if r["status"] == "ok" and os.path.exists(r["path"]):
        files.setdefault(r["screen_id"], r["path"])
for d in ("data/raw/pdfs", "data/raw/pdfs_oa"):
    for p in (q.replace("\\", "/") for q in glob.glob(f"{d}/R?????.pdf")):
        sid = os.path.basename(p)[:-4]
        if sid in need: files.setdefault(sid, p)

out = {"main": [], "sensitivity": []}
for sid in sorted(files):
    if sid not in need or sid in jf: continue
    st = tp.get(sid, {}).get("stratum", "B")
    sel = tp.get(sid, {}).get("selected", "True") == "True"
    f = files[sid]
    pages = None
    if f.endswith(".pdf"):
        try:
            with pymupdf.open(f) as doc: pages = doc.page_count
        except Exception:
            pages = -1
    item = {"screen_id": sid, "stratum": st, "file": f"{ROOT}/{f}", "pages": pages,
            "out_E1": f"{ROOT}/{RES}/E1_{sid}.json", "out_E2": f"{ROOT}/{RES}/E2_{sid}.json"}
    out["main" if (st == "A" or sel) else "sensitivity"].append(item)

os.makedirs(RES, exist_ok=True)
json.dump(out, open("data/processed/extraction/queue_v2.json", "w", encoding="utf-8"), indent=1)
batches = {}
for pas in ("E1", "E2"):
    for part in ("main", "sensitivity"):
        todo = [x for x in out[part] if not os.path.exists(x["out_" + pas])]
        for i in range(0, len(todo), B):
            batches[f"{pas}_{part}_{i // B + 1:03d}"] = [{"screen_id": x["screen_id"], "file": x["file"], "pages": x["pages"], "out": x["out_" + pas]} for x in todo[i:i + B]]
json.dump(batches, open("data/processed/extraction/batches_v2.json", "w", encoding="utf-8"), indent=1)
for part in out:
    n = len(out[part]); pdf = sum(1 for x in out[part] if x["pages"] is not None)
    print(f"{part}: {n} articles ({pdf} PDF, {n - pdf} text) | A {sum(x['stratum'] == 'A' for x in out[part])}"
          f" | unreadable PDF {sum(1 for x in out[part] if x['pages'] == -1)} | PDF > 20 pages {sum(1 for x in out[part] if (x['pages'] or 0) > 20)}")
print(f"batches of {B}: {len(batches)} (E1 + E2)")
