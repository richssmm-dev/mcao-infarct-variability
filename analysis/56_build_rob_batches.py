"""56_build_rob_batches.py
Queue for the risk-of-bias assessment (protocol item 11): SYRCLE (10 domains) and CAMARADES (10 items), one
judgement per INCLUDED study. Studies whose full text is a figure-only source are still assessed, since the
judgement is made from the Methods, not from the figures.
Only articles with ft_decision = include are queued: risk of bias is judged for the studies that enter the
synthesis. Articles already assessed are skipped.
Output: data/processed/extraction/rob_batches.json (keys RB_NNN); results to data/processed/extraction/rob/
Run: python analysis/56_build_rob_batches.py [--batch 5]
"""
import csv, json, os, sys

B = "data/processed/extraction"
BATCH = int(sys.argv[sys.argv.index("--batch") + 1]) if "--batch" in sys.argv else 5
ROOT = os.path.abspath(".").replace("\\", "/")
OUT = f"{ROOT}/{B}/rob"
os.makedirs(OUT, exist_ok=True)

Q = json.load(open(f"{B}/queue_v2.json", encoding="utf-8"))
files = {x["screen_id"]: x["file"] for p in Q.values() for x in p}
inc = [r for r in csv.DictReader(open(f"{B}/final_articles.csv", encoding="utf-8")) if r["ft_decision"] == "include"]

items = []
for r in inc:
    sid = r["screen_id"]
    f = files.get(sid)
    out = f"{OUT}/RB_{sid}.json"
    if not f or os.path.exists(out): continue
    items.append({"screen_id": sid, "file": f, "set": r["set"], "out": out})
batches = {f"RB_{i // BATCH + 1:03d}": items[i:i + BATCH] for i in range(0, len(items), BATCH)}
json.dump(batches, open(f"{B}/rob_batches.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
done = sum(1 for r in inc if os.path.exists(f"{OUT}/RB_{r['screen_id']}.json"))
print(f"included studies: {len(inc)} | already assessed: {done} | to do: {len(items)} | batches of {BATCH}: {len(batches)}")
