"""36_build_digitize_batches.py
Queue for assisted digitisation (protocol amendment 2026-12-11): one item per article with figure-only control groups
(data/processed/extraction/digitize_queue.csv, from 33_*.py). Each item gives the source (PDF, or the folder of figure
images fetched by 35_*.py for text-only articles), the groups to digitise and the two output files D1_/D2_<id>.json.
Items whose output exists are skipped. Main analysis first, then sensitivity.
Output: data/processed/extraction/digitize_batches.json  keys D1_<set>_NNN / D2_<set>_NNN (N articles each)
Run: python analysis/36_build_digitize_batches.py [--batch 4]
"""
import csv, glob, json, os, sys

B = int(sys.argv[sys.argv.index("--batch") + 1]) if "--batch" in sys.argv else 4
ROOT = os.path.abspath(".").replace("\\", "/")
RES = f"{ROOT}/data/processed/extraction/digitized"
os.makedirs(RES, exist_ok=True)
Q = json.load(open("data/processed/extraction/queue_v2.json", encoding="utf-8"))
files = {x["screen_id"]: x["file"] for p in Q.values() for x in p}
arts = {}
for r in csv.DictReader(open("data/processed/extraction/digitize_queue.csv", encoding="utf-8")):
    arts.setdefault((r["set"], r["study_id"]), []).append({k: r[k] for k in ("group_id", "group_label", "figure_id", "unit_reported", "n_analyzed", "dispersion_type", "page_or_section")})
batches = {}
for part in ("main", "sensitivity"):
    for pas in ("D1", "D2"):
        todo = []
        for (s, sid), groups in sorted(arts.items()):
            if s != part or os.path.exists(f"{RES}/{pas}_{sid}.json"): continue
            f = files[sid]
            figs = sorted(glob.glob(f"data/raw/figures/{sid}/*"))
            src = f if f.endswith(".pdf") else (f"{ROOT}/data/raw/figures/{sid}" if figs else "")
            todo.append({"screen_id": sid, "source": src, "text_file": f, "groups": groups, "out": f"{RES}/{pas}_{sid}.json"})
        for i in range(0, len(todo), B):
            batches[f"{pas}_{part}_{i // B + 1:03d}"] = todo[i:i + B]
json.dump(batches, open("data/processed/extraction/digitize_batches.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
nosrc = {x["screen_id"] for v in batches.values() for x in v if not x["source"]}
print({p: sum(1 for k in batches if k.startswith(p)) for p in ("D1_main", "D2_main", "D1_sens", "D2_sens")}, "| articles without figure source:", len(nosrc))
