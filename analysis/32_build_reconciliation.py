"""32_build_reconciliation.py
Protocol item 10.4: disagreements between E1 and E2 are resolved by a third pass against the article text.
For every article with both extractions and at least one disagreement in data/processed/extraction/compare_E1_E2.csv
(written by 29_compare_extractions.py), a reconciliation item is queued: {screen_id, file, pages, e1, e2,
disagreements: [...], out: R_<screen_id>.json}. Articles already reconciled are skipped.
Articles with E1 only, or with E1 and E2 in full agreement, need no reconciliation (final = E1; see 33_*.py later).
Output: data/processed/extraction/reconcile_batches.json (keys RC_NNN, N items each)
Run: python analysis/32_build_reconciliation.py [--batch 6]
"""
import csv, json, os, sys

B = int(sys.argv[sys.argv.index("--batch") + 1]) if "--batch" in sys.argv else 6
ROOT = os.path.abspath(".").replace("\\", "/")
RES = f"{ROOT}/data/processed/extraction/results"
Q = json.load(open("data/processed/extraction/queue_v2.json", encoding="utf-8"))
files = {x["screen_id"]: (x["file"], x["pages"]) for part in Q.values() for x in part}
dis = {}
for r in csv.DictReader(open("data/processed/extraction/compare_E1_E2.csv", encoding="utf-8")):
    dis.setdefault(r["screen_id"], []).append({k: r[k] for k in ("level", "group", "field", "E1", "E2")})
items = []
for sid in sorted(dis):
    if os.path.exists(f"{RES}/R_{sid}.json") or sid not in files: continue
    f, pages = files[sid]
    items.append({"screen_id": sid, "file": f, "pages": pages, "e1": f"{RES}/E1_{sid}.json", "e2": f"{RES}/E2_{sid}.json",
                  "disagreements": dis[sid], "out": f"{RES}/R_{sid}.json"})
batches = {f"RC_{i // B + 1:03d}": items[i:i + B] for i in range(0, len(items), B)}
json.dump(batches, open("data/processed/extraction/reconcile_batches.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"articles to reconcile: {len(items)} | batches of {B}: {len(batches)}")
