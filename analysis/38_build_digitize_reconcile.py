"""38_build_digitize_reconcile.py
Third digitisation pass (protocol amendment 2026-12-11, step 3): for every group where D1 and D2 differ by more than
5% in the mean or 10% in the dispersion (data/processed/extraction/digitize_disagreements.csv, written by 37_*.py), a
third reading of the figure decides the final value. One item per article; D3_<id>.json holds only the disputed groups.
Output: data/processed/extraction/digitize_reconcile_batches.json (keys D3_NNN)
Run: python analysis/38_build_digitize_reconcile.py [--batch 4]
"""
import csv, glob, json, os, sys

B = int(sys.argv[sys.argv.index("--batch") + 1]) if "--batch" in sys.argv else 4
ROOT = os.path.abspath(".").replace("\\", "/")
DIG = f"{ROOT}/data/processed/extraction/digitized"
Q = json.load(open("data/processed/extraction/queue_v2.json", encoding="utf-8"))
files = {x["screen_id"]: x["file"] for p in Q.values() for x in p}
meta = {r["group_id"]: r for r in csv.DictReader(open("data/processed/extraction/digitize_queue.csv", encoding="utf-8"))}
bad = {}
for r in csv.DictReader(open("data/processed/extraction/digitize_disagreements.csv", encoding="utf-8")):
    g = meta.get(r["group_id"], {})
    bad.setdefault(r["screen_id"], []).append({**{k: r[k] for k in ("group_id", "D1_mean", "D2_mean", "D1_disp", "D2_disp")},
                                               "group_label": g.get("group_label", ""), "figure_id": g.get("figure_id", ""), "unit_reported": g.get("unit_reported", "")})
items = []
for sid, groups in sorted(bad.items()):
    if os.path.exists(f"{DIG}/D3_{sid}.json"): continue
    figs = sorted(glob.glob(f"data/raw/figures/{sid}/*"))
    f = files.get(sid, "")
    items.append({"screen_id": sid, "source": f if f.endswith(".pdf") else (f"{ROOT}/data/raw/figures/{sid}" if figs else ""),
                  "d1": f"{DIG}/D1_{sid}.json", "d2": f"{DIG}/D2_{sid}.json", "groups": groups, "out": f"{DIG}/D3_{sid}.json"})
batches = {f"D3_{i // B + 1:03d}": items[i:i + B] for i in range(0, len(items), B)}
json.dump(batches, open("data/processed/extraction/digitize_reconcile_batches.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"articles with disputed groups: {len(items)} | groups {sum(len(x['groups']) for x in items)} | batches of {B}: {len(batches)}")
