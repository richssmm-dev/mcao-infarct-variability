"""44_validation_generalisability.py
Is the accuracy measured on the validation set a fair estimate for the groups that actually enter the review?

The validation can only use control groups whose value is published as a number AND drawn in a figure. Those figures
may be easier to read than the figures of studies that report results only graphically, in which case the validated
accuracy would be optimistic. This script tests that directly instead of leaving it as a caveat: it compares the two
sets on what determines reading error, namely how many pixels a measurement rests on (px_per_errorbar, recorded by
the high-resolution pass) and the relative length of the error bar (dispersion / mean), which drives the error.
Output: printed comparison; data/processed/extraction/validation_generalisability.csv
Run: python analysis/44_validation_generalisability.py
"""
import csv, glob, json, os, re, statistics

def load(p):
    return json.loads(re.sub(r"^```(json)?|```$", "", open(p, encoding="utf-8").read().strip()).strip())


def num(v):
    try: return float(str(v).replace(",", "."))
    except Exception: return None


val_ids = {r["group_id"] for r in csv.DictReader(open("data/processed/extraction/validation_truth.csv", encoding="utf-8"))}
# relative error-bar length in each set
val_cv, rev_cv = [], []
for r in csv.DictReader(open("data/processed/extraction/validation_truth.csv", encoding="utf-8")):
    m, d = num(r["true_mean"]), num(r["true_dispersion"])
    if m and d is not None: val_cv.append(abs(d / m))
for r in csv.DictReader(open("data/processed/extraction/digitized_final.csv", encoding="utf-8")):
    m, d = num(r["digitised_mean"]), num(r["digitised_dispersion"])
    if m and d is not None and r["group_id"] not in val_ids: rev_cv.append(abs(d / m))
# pixels per error bar, from the high-resolution pass (only recorded there)
px = {"validation": [], "review": []}
for p in glob.glob("data/processed/extraction/digitized_hires/H_*.json"):
    for g in load(p).get("groups", []):
        v = num(g.get("px_per_errorbar"))
        if v is not None: px["validation" if g.get("group_id") in val_ids else "review"].append(v)


def desc(xs):
    if not xs: return "sem dados"
    q = statistics.quantiles(xs, n=4) if len(xs) > 3 else [statistics.median(xs)] * 3
    return f"n={len(xs)} mediana {statistics.median(xs):.3f} (Q1 {q[0]:.3f}, Q3 {q[2]:.3f})"


print("comprimento relativo da barra de erro (dispersao/media):")
print("  grupos da validacao :", desc(val_cv))
print("  grupos da revisao   :", desc(rev_cv))
print("  fracao com barra curta (<8%): validacao "
      f"{sum(c < .08 for c in val_cv) / max(len(val_cv), 1):.0%} | revisao {sum(c < .08 for c in rev_cv) / max(len(rev_cv), 1):.0%}")
print("pixels por barra de erro (passagem 600 dpi):")
print("  validacao:", desc(px["validation"]))
print("  revisao  :", desc(px["review"]))
with open("data/processed/extraction/validation_generalisability.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["set", "metric", "n", "median", "q1", "q3"])
    for name, xs in (("validation", val_cv), ("review", rev_cv)):
        if xs:
            q = statistics.quantiles(xs, n=4) if len(xs) > 3 else [statistics.median(xs)] * 3
            w.writerow([name, "dispersion_over_mean", len(xs), round(statistics.median(xs), 4), round(q[0], 4), round(q[2], 4)])
    for name, xs in px.items():
        if xs:
            q = statistics.quantiles(xs, n=4) if len(xs) > 3 else [statistics.median(xs)] * 3
            w.writerow([name, "px_per_errorbar", len(xs), round(statistics.median(xs), 1), round(q[0], 1), round(q[2], 1)])
