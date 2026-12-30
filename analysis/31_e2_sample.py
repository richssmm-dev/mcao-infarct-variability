"""31_e2_sample.py
Protocol amendment 2026-12-06 (item 10.4): the second independent extraction (E2) is done on a random 30% sample of the
articles with full text instead of all articles. The sample is drawn once (seed 20261206) separately within each set
(main analysis, sensitivity) from data/processed/extraction/queue_v2.json, and saved; later runs only add articles that
entered the queue after the draw, each with probability 0.30 (same seed + screen_id, so the draw is reproducible).
E2 results that already existed outside the sample are kept and reconciled, but agreement is reported on the sample.
Outputs: data/processed/extraction/e2_sample.csv (screen_id, set, in_sample, e2_done_before_draw)
         batches_v2.json: E2_* keys replaced by E2s_<set>_NNN keys holding only sampled articles without E2 output;
         E1_* keys are left untouched (a running E1 dispatcher keeps its batch numbering).
Run: python analysis/31_e2_sample.py [--batch 6]
"""
import csv, hashlib, json, os, random, sys

B = int(sys.argv[sys.argv.index("--batch") + 1]) if "--batch" in sys.argv else 6
Q = json.load(open("data/processed/extraction/queue_v2.json", encoding="utf-8"))
OUT = "data/processed/extraction/e2_sample.csv"
prev = {r["screen_id"]: r for r in csv.DictReader(open(OUT, encoding="utf-8"))} if os.path.exists(OUT) else {}
rows = dict(prev)
for part in ("main", "sensitivity"):
    items = [x for x in Q[part] if x["screen_id"] not in prev]
    if not prev:  # first draw: exactly 30% of the set
        rng = random.Random(20261206 + (part == "sensitivity"))
        ids = sorted(x["screen_id"] for x in items)
        chosen = set(rng.sample(ids, round(0.30 * len(ids))))
    else:  # articles added later: independent Bernoulli(0.30) draw per article
        chosen = {x["screen_id"] for x in items
                  if int(hashlib.sha256(f"20261206{x['screen_id']}".encode()).hexdigest(), 16) % 1000 < 300}
    for x in items:
        rows[x["screen_id"]] = {"screen_id": x["screen_id"], "set": part, "in_sample": str(x["screen_id"] in chosen),
                                "e2_done_before_draw": str(os.path.exists(x["out_E2"]))}
with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "set", "in_sample", "e2_done_before_draw"]); w.writeheader()
    w.writerows(sorted(rows.values(), key=lambda r: r["screen_id"]))

bp = "data/processed/extraction/batches_v2.json"
batches = {k: v for k, v in json.load(open(bp, encoding="utf-8")).items() if not k.startswith("E2")}
for part in ("main", "sensitivity"):
    todo = [x for x in Q[part] if rows[x["screen_id"]]["in_sample"] == "True" and not os.path.exists(x["out_E2"])]
    for i in range(0, len(todo), B):
        batches[f"E2s_{part}_{i // B + 1:03d}"] = [{"screen_id": x["screen_id"], "file": x["file"], "pages": x["pages"], "out": x["out_E2"]} for x in todo[i:i + B]]
json.dump(batches, open(bp, "w", encoding="utf-8"), indent=1)
for part in ("main", "sensitivity"):
    r = [v for v in rows.values() if v["set"] == part]
    s = [v for v in r if v["in_sample"] == "True"]
    print(f"{part}: {len(r)} articles | E2 sample {len(s)} | sample already with E2 {sum(v['e2_done_before_draw'] == 'True' for v in s)}"
          f" | E2 outside sample kept {sum(v['e2_done_before_draw'] == 'True' for v in r if v['in_sample'] != 'True')}"
          f" | E2s batches {sum(1 for k in batches if k.startswith('E2s_' + part))}")
