"""46_implausibility_screen.py
Screen for digitised values that are probably the WRONG OBJECT (wrong panel, wrong group, wrong measure).

The pipeline validation (45_*.py) showed that the residual error of the digitisation is not imprecision: when two
independent readings agree they agree to three significant figures, and the few bad values come from both readers
measuring the same wrong bar in an ambiguous figure. Double reading cannot catch that, because the ambiguity is in
the figure and not in the reader. What those values have in common is that they fall outside the range the unit
allows or far from every other control group measured in the same unit, so they can be screened statistically.

Flags, per group:
  out_of_range   percentage units outside 0-100, or a non-positive value
  unit_outlier   more than 3 median absolute deviations from the median of its unit category (robust z > 3)
  intra_article  differs by more than 5x from another control group of the same article in the same unit
Flagged groups go to a third reading (keys S_NNN) that is told what looks wrong, so it can confirm or correct.
Outputs: data/processed/extraction/implausible_groups.csv and screen_batches.json
Run: python analysis/46_implausibility_screen.py [--batch 4]
"""
import csv, glob, json, os, re, statistics, sys

B = "data/processed/extraction"
BATCH = int(sys.argv[sys.argv.index("--batch") + 1]) if "--batch" in sys.argv else 4
ROOT = os.path.abspath(".").replace("\\", "/")
OUT = f"{ROOT}/{B}/digitized_screened"
os.makedirs(OUT, exist_ok=True)
Q = json.load(open(f"{B}/queue_v2.json", encoding="utf-8"))
files = {x["screen_id"]: x["file"] for p in Q.values() for x in p}


def num(v):
    try: return float(str(v).replace(",", "."))
    except Exception: return None


rows = [r for r in csv.DictReader(open(f"{B}/digitized_final.csv", encoding="utf-8")) if num(r["digitised_mean"]) is not None]
def unit_key(u):
    u = (u or "").lower()
    if "%" in u or "percent" in u or "pct" in u: return "percent"
    if "mm3" in u or "mm³" in u or "mm 3" in u: return "mm3"
    return "other"


by_unit = {}
for r in rows: by_unit.setdefault(unit_key(r["unit_reported"]), []).append(num(r["digitised_mean"]))
med = {k: statistics.median(v) for k, v in by_unit.items()}
mad = {k: statistics.median([abs(x - med[k]) for x in v]) or 1e-9 for k, v in by_unit.items()}
by_art = {}
for r in rows: by_art.setdefault((r["study_id"], unit_key(r["unit_reported"])), []).append(num(r["digitised_mean"]))

flagged = []
for r in rows:
    m, u = num(r["digitised_mean"]), unit_key(r["unit_reported"])
    why = []
    if m <= 0: why.append("valor <= 0")
    if u == "percent" and m > 100: why.append("percentual > 100")
    z = 0.6745 * abs(m - med[u]) / mad[u]
    if z > 3: why.append(f"fora da distribuicao da unidade (z robusto {z:.1f}; mediana {med[u]:.3g})")
    peers = [x for x in by_art[(r["study_id"], u)] if x != m and x > 0]
    if peers and m > 0 and (m / min(peers) > 5 or max(peers) / m > 5):
        why.append(f"difere >5x de outro grupo do mesmo artigo ({min(peers):.3g}-{max(peers):.3g})")
    if why:
        flagged.append({**{k: r[k] for k in ("group_id", "study_id", "set", "figure_id", "unit_reported",
                                             "digitised_mean", "digitised_dispersion", "value_source")},
                        "why": "; ".join(why)})
with open(f"{B}/implausible_groups.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(flagged[0]) if flagged else ["group_id"]); w.writeheader(); w.writerows(flagged)

by_sid = {}
for r in flagged:
    sid = r["study_id"]
    f = files.get(sid, "")
    src = f if f.endswith(".pdf") else (f"{ROOT}/data/raw/figures/{sid}" if glob.glob(f"data/raw/figures/{sid}/*") else "")
    if not src: continue
    by_sid.setdefault(sid, {"screen_id": sid, "source": src, "out": f"{OUT}/S_{sid}.json", "groups": []})["groups"].append(
        {"group_id": r["group_id"], "figure_id": r["figure_id"], "unit_reported": r["unit_reported"],
         "previous_mean": r["digitised_mean"], "previous_dispersion": r["digitised_dispersion"], "what_looks_wrong": r["why"]})
items = [v for v in by_sid.values() if not os.path.exists(v["out"])]
batches = {f"S_{i // BATCH + 1:03d}": items[i:i + BATCH] for i in range(0, len(items), BATCH)}
json.dump(batches, open(f"{B}/screen_batches.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"grupos com valor: {len(rows)} | sinalizados: {len(flagged)} ({len(flagged) / len(rows):.1%}) em {len(by_sid)} artigos | lotes: {len(batches)}")
for k in ("valor <= 0", "percentual > 100", "fora da distribuicao", "difere >5x"):
    print(f"  {k}: {sum(1 for r in flagged if k in r['why'])}")
