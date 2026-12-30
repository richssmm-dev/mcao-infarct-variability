"""40_build_validation_set.py
Blind validation of the assisted digitisation against published ground truth (protocol amendment 2026-12-16).
Control groups whose infarct value was extracted from TEXT or TABLE and whose article also shows the value in a
figure are a gold standard: the printed number is the truth, the figure can be digitised independently. A random
sample (seed 20261216) is queued for a digitiser that is NOT given the published value; the comparison is done
afterwards by 41_*.py.
Output: data/processed/extraction/validation_batches.json (keys V_NNN) and validation_truth.csv (kept apart from the
batches so the digitiser never sees it).
Run: python analysis/40_build_validation_set.py [--n 100] [--batch 4]
"""
import csv, glob, json, os, random, sys

N = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 100
B = int(sys.argv[sys.argv.index("--batch") + 1]) if "--batch" in sys.argv else 4
ROOT = os.path.abspath(".").replace("\\", "/")
OUT = f"{ROOT}/data/processed/extraction/validated"
os.makedirs(OUT, exist_ok=True)
Q = json.load(open("data/processed/extraction/queue_v2.json", encoding="utf-8"))
files = {x["screen_id"]: x["file"] for p in Q.values() for x in p}

cand = []
for r in csv.DictReader(open("data/processed/extraction/final_groups.csv", encoding="utf-8")):
    fig = (r.get("table_or_figure_id") or "") + " " + (r.get("figure_id") or "")
    if (r.get("value_source") in ("text", "table") and r.get("infarct_mean") not in ("", "None", None)
            and "ig" in fig and r.get("dispersion_value") not in ("", "None", None)):
        f = files.get(r["study_id"], "")
        src = f if f.endswith(".pdf") else (f"{ROOT}/data/raw/figures/{r['study_id']}" if glob.glob(f"data/raw/figures/{r['study_id']}/*") else "")
        if src: cand.append({**r, "source": src})
rng = random.Random(20261216)
sample = sorted(rng.sample(cand, min(N, len(cand))), key=lambda r: r["group_id"])

with open("data/processed/extraction/validation_truth.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["group_id", "study_id", "true_mean", "true_dispersion", "dispersion_type", "unit_reported", "n_analyzed", "value_source", "table_or_figure_id"])
    w.writeheader()
    for r in sample:
        w.writerow({"group_id": r["group_id"], "study_id": r["study_id"], "true_mean": r["infarct_mean"],
                    "true_dispersion": r["dispersion_value"], "dispersion_type": r.get("dispersion_type", ""),
                    "unit_reported": r.get("unit_reported", ""), "n_analyzed": r.get("n_analyzed", ""),
                    "value_source": r["value_source"], "table_or_figure_id": r.get("table_or_figure_id", "")})

by_art = {}
for r in sample:  # the digitiser gets the figure id and group label only - never the published number
    by_art.setdefault(r["study_id"], {"screen_id": r["study_id"], "source": r["source"], "groups": [],
                                      "out": f"{OUT}/V_{r['study_id']}.json"})["groups"].append(
        {"group_id": r["group_id"], "group_label": r.get("group_label", ""),
         "figure_id": (r.get("figure_id") or r.get("table_or_figure_id") or ""), "unit_hint": r.get("unit_reported", "")})
items = [v for v in by_art.values() if not os.path.exists(v["out"])]
batches = {f"V_{i // B + 1:03d}": items[i:i + B] for i in range(0, len(items), B)}
json.dump(batches, open("data/processed/extraction/validation_batches.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"candidates (numeric + figure): {len(cand)} | sampled groups: {len(sample)} in {len(by_art)} articles | batches: {len(batches)}")
