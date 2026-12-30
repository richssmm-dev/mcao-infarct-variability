"""41_validation_accuracy.py
Accuracy of the assisted digitisation against published ground truth (protocol amendment 2026-12-16).
Compares the blind readings in data/processed/extraction/validated/V_*.json with the numbers published in the text
or tables of the same articles (data/processed/extraction/validation_truth.csv, which the blind digitiser never saw).
Reports, for the mean and for the dispersion: median absolute relative error (and its 95% CI by bootstrap), the 90th
percentile, the proportion within 5% and within 10%, and the signed median error (to show whether the digitisation
reads systematically high or low).
Output: data/processed/extraction/validation_accuracy.csv (one row per group) and a summary on screen.
Run: python analysis/41_validation_accuracy.py
"""
import csv, glob, json, os, random, re, statistics

V = "data/processed/extraction/validated"


def load(p):
    return json.loads(re.sub(r"^```(json)?|```$", "", open(p, encoding="utf-8").read().strip()).strip())


def num(v):
    try: return float(str(v).replace(",", "."))
    except Exception: return None


truth = {r["group_id"]: r for r in csv.DictReader(open("data/processed/extraction/validation_truth.csv", encoding="utf-8"))}
# VB_*.json (re-read under enforced blinding, 2026-12-17) replaces the first reading of the same group
reread = {g["group_id"]: g for p in glob.glob("data/processed/extraction/validated_blind/VB_*.json")
          for g in load(p).get("groups", []) if g.get("group_id")}
rows = []
for p in sorted(glob.glob(f"{V}/V_*.json")):
    for g in load(p).get("groups", []):
        g = reread.get(g.get("group_id"), g)
        t = truth.get(g.get("group_id"))
        if not t: continue
        tm, td = num(t["true_mean"]), num(t["true_dispersion"])
        dm, dd = num(g.get("mean")), num(g.get("dispersion_value"))
        em = abs(dm - tm) / abs(tm) if (dm is not None and tm not in (None, 0)) else None
        ed = abs(dd - td) / abs(td) if (dd is not None and td not in (None, 0)) else None
        rows.append({"group_id": g["group_id"], "study_id": t["study_id"], "true_mean": tm, "digitised_mean": dm,
                     "rel_err_mean": None if em is None else round(em, 4), "signed_err_mean": None if dm is None or tm in (None, 0) else round((dm - tm) / tm, 4),
                     "true_dispersion": td, "digitised_dispersion": dd, "rel_err_dispersion": None if ed is None else round(ed, 4),
                     "unit_reported": t["unit_reported"], "figure": t["table_or_figure_id"], "note": g.get("note", ""),
                     "blind_ok": g.get("group_id") in reread or not re.search(r"saw|glimps|visible|printed value|accidental|vi o valor", g.get("note", ""), re.I),
                     "reread_blind": g.get("group_id") in reread})
with open("data/processed/extraction/validation_accuracy.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["group_id"]); w.writeheader(); w.writerows(rows)


def boot_ci(xs, f=statistics.median, n=2000):
    rng = random.Random(1)
    b = sorted(f([rng.choice(xs) for _ in xs]) for _ in range(n))
    return b[int(0.025 * n)], b[int(0.975 * n)]


def report(name, errs, signed=None):
    if not errs: print(f"{name}: no comparable values"); return
    lo, hi = boot_ci(errs)
    print(f"{name}: n={len(errs)} | median abs. rel. error {statistics.median(errs):.1%} (95% CI {lo:.1%}-{hi:.1%})"
          f" | p90 {sorted(errs)[int(0.9 * len(errs)) - 1]:.1%} | within 5% {sum(e <= .05 for e in errs) / len(errs):.0%}"
          f" | within 10% {sum(e <= .10 for e in errs) / len(errs):.0%}"
          + (f" | signed median {statistics.median(signed):+.1%}" if signed else ""))


blind = [r for r in rows if r["blind_ok"]]
print(f"groups compared: {len(rows)} | unreadable in blind pass: {sum(1 for r in rows if r['digitised_mean'] is None)}"
      f" | blinding broken (excluded from primary): {sum(1 for r in rows if not r['blind_ok'])}")
for label, rs in (("PRIMARY (blinding intact)", blind), ("all groups", rows)):
    print(f"-- {label}")
    report("  mean", [r["rel_err_mean"] for r in rs if r["rel_err_mean"] is not None],
           [r["signed_err_mean"] for r in rs if r["signed_err_mean"] is not None])
    report("  dispersion", [r["rel_err_dispersion"] for r in rs if r["rel_err_dispersion"] is not None])
rows_all = rows; rows = blind
worst = sorted((r for r in rows if r["rel_err_mean"] is not None), key=lambda r: -r["rel_err_mean"])[:5]
print("largest errors:", [(r["group_id"], f"{r['rel_err_mean']:.0%}", r["true_mean"], r["digitised_mean"]) for r in worst])
