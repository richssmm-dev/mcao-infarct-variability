"""45_pipeline_validation.py
Accuracy of the digitisation PROCEDURE as actually used for the review data, measured against published values.

41_*.py measured one blind reading. The data of the review, however, come from two independent readings with
adjudication of the disagreements, which is precisely the design that catches a reader measuring the wrong bar.
Here the same rule is applied to the validation set: reading 1 (validated/V_*, with validated_blind/VB_* replacing
the groups whose blinding had failed) and reading 2 (validated_second/V2_*) are combined exactly as in production —
agreement within 5% (mean) and 10% (dispersion) gives the mean of the two; otherwise the group is marked for
adjudication — and the result is compared with the number published in the article.
Reported: accuracy of the agreeing groups (what the pipeline delivers without a third reading), how many groups the
pipeline would send to adjudication, and how many of the single-reading gross errors (> 20%) the second reading
catches. Groups sent to adjudication are listed so a third reading can resolve them.
Output: data/processed/extraction/pipeline_validation.csv
Run: python analysis/45_pipeline_validation.py
"""
import csv, glob, json, os, re, statistics

B = "data/processed/extraction"


def load(p):
    return json.loads(re.sub(r"^```(json)?|```$", "", open(p, encoding="utf-8").read().strip()).strip())


def num(v):
    try: return float(str(v).replace(",", "."))
    except Exception: return None


def collect(pattern):
    out = {}
    for p in glob.glob(pattern):
        for g in load(p).get("groups", []):
            if g.get("group_id"): out[g["group_id"]] = g
    return out


r1 = collect(f"{B}/validated/V_*.json"); r1.update(collect(f"{B}/validated_blind/VB_*.json"))
adjr = collect(f"{B}/validated_adjudicated/VA_*.json")  # third blind reading of the groups the two readings split on
r2 = collect(f"{B}/validated_second/V2_*.json")
truth = {r["group_id"]: r for r in csv.DictReader(open(f"{B}/validation_truth.csv", encoding="utf-8"))}

rows = []
for gid, t in sorted(truth.items()):
    a, b = r1.get(gid), r2.get(gid)
    tm, td = num(t["true_mean"]), num(t["true_dispersion"])
    m1, m2 = (num(a.get("mean")) if a else None), (num(b.get("mean")) if b else None)
    d1, d2 = (num(a.get("dispersion_value")) if a else None), (num(b.get("dispersion_value")) if b else None)
    if m1 is None or m2 is None:
        status, fm, fd = ("one_reading_only" if (m1 or m2) else "unreadable"), (m1 if m1 is not None else m2), (d1 if d1 is not None else d2)
    else:
        rm = abs(m1 - m2) / max(abs(m1), abs(m2), 1e-9)
        rd = abs((d1 or 0) - (d2 or 0)) / max(abs(d1 or 0), abs(d2 or 0), 1e-9) if (d1 or d2) else 0.0
        if rm <= 0.05 and rd <= 0.10:
            status, fm, fd = "agree", (m1 + m2) / 2, (statistics.mean([x for x in (d1, d2) if x is not None]) if (d1 or d2) else None)
        elif gid in adjr:
            c = adjr[gid]
            status, fm, fd = "adjudicated", num(c.get("mean")), num(c.get("dispersion_value"))
        else:
            status, fm, fd = "to_adjudicate", None, None
    err = abs(fm - tm) / abs(tm) if (fm is not None and tm) else None
    e1 = abs(m1 - tm) / abs(tm) if (m1 is not None and tm) else None
    rows.append({"group_id": gid, "status": status, "true_mean": tm, "r1_mean": m1, "r2_mean": m2,
                 "final_mean": None if fm is None else round(fm, 4), "rel_err_final": None if err is None else round(err, 4),
                 "rel_err_reading1": None if e1 is None else round(e1, 4),
                 "true_dispersion": td, "final_dispersion": None if fd is None else round(fd, 4),
                 "rel_err_disp_final": None if (fd is None or not td) else round(abs(fd - td) / abs(td), 4)})
with open(f"{B}/pipeline_validation.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

agree = [r for r in rows if r["status"] in ("agree", "adjudicated") and r["rel_err_final"] is not None]
adj = [r for r in rows if r["status"] == "to_adjudicate"]
gross1 = [r for r in rows if r["rel_err_reading1"] is not None and r["rel_err_reading1"] > 0.20]
caught = [r for r in gross1 if r["status"] == "to_adjudicate"]
em = [r["rel_err_final"] for r in agree]
ed = [r["rel_err_disp_final"] for r in agree if r["rel_err_disp_final"] is not None]
print(f"groups {len(rows)} | final (agree + adjudicated) {len(agree)} | still open {len(adj)} | one reading only/unreadable {len(rows) - len(agree) - len(adj)}")
if em:
    print(f"  mean, pipeline output: median abs. rel. error {statistics.median(em):.2%} | p90 {sorted(em)[int(.9 * len(em)) - 1]:.1%}"
          f" | within 5% {sum(e <= .05 for e in em) / len(em):.0%} | gross (>20%) {sum(e > .2 for e in em)}")
if ed:
    print(f"  dispersion, pipeline output: median {statistics.median(ed):.1%} | within 10% {sum(e <= .10 for e in ed) / len(ed):.0%}")
print(f"gross errors of a single reading: {len(gross1)} | of those, flagged by the second reading: {len(caught)}"
      f" ({len(caught) / max(len(gross1), 1):.0%}) | surviving into the pipeline output: {sum(1 for r in agree if r['rel_err_final'] > .2)}")
print("to adjudicate:", [r["group_id"] for r in adj][:20])
