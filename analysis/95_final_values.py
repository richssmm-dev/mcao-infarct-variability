"""Pick one value per preprint control group, and say which pass it came from.

Four passes now exist on disk for this stratum and they are not interchangeable:

  D1  the first reading. Its early half was eyeballed from enlarged crops, and
      the D1/D2 comparison showed that method reads the whisker long, because
      the bar's own top outline merges into it. Its later half documents a row
      profile and agrees with everything else.
  D2  the blind second reading of the 30% sample, made throughout by threshold
      and row profile.
  R1  the programmatic re-reading of the eyeballed groups that had no D2,
      automatic where the panel allowed it (analysis/93_reread_dispersion.py)
      and by hand where it did not (analysis/94_write_reread.py).
  D3  adjudication, which has not been done yet.

The rule here is that a group's value comes from a reading made by profile,
never from an eyeballed one, and that is the whole of it:

  0. D3, where the group was adjudicated and the adjudication changed it.
  1. otherwise R1, where one exists.
  2. otherwise D1, where its own note shows it was profiled.
  3. otherwise D2.
  4. otherwise D1, which at this point means only the groups read as
     individual points or as a box plot, where no whisker was measured against
     a bar top and the eyeballing problem does not arise.

Where a group has two profiled readings that disagree by more than the
protocol's tolerance, the group is marked for adjudication and the chosen
value is provisional.

Usage: python analysis/95_final_values.py [tol_mean] [tol_disp]
Writes data/processed/sr_preprints/final_values.csv
"""
import csv
import glob
import io
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = os.path.join(HERE, "data", "processed", "sr_preprints")
DIG = os.path.join(SR, "digitized")
PROFILED = ("row profile", "profile", "threshold", "pixel run", "run of",
            "probe", "column profile")


def load(prefix):
    out = {}
    for f in sorted(glob.glob(os.path.join(DIG, prefix + "_*.json"))):
        for g in json.load(io.open(f, encoding="utf-8"))["groups"]:
            out[g["group_id"]] = g
    return out


def value_of(g):
    """mean and dispersion in the panel's own units, or (None, None)."""
    # An adjudication can replace a digitised reading with a number the paper
    # states in its text. That is strictly better evidence than any pixel, so
    # it is taken whole and the calibration is not consulted.
    if g.get("mean_value") not in (None, ""):
        d = g.get("dispersion_value")
        return float(g["mean_value"]), None if d in (None, "") else float(d)
    c = g["calibration"]
    k = (c["v1"] - c["v0"]) / float(c["p0"] - c["p1"])
    if g.get("points_px"):
        vals = [c["v0"] + (c["p0"] - p) * k for p in g["points_px"]]
        if len(vals) < 2:
            return (vals[0] if vals else None), None
        return statistics.mean(vals), statistics.stdev(vals)
    if g.get("median_px") not in (None, ""):
        return c["v0"] + (c["p0"] - g["median_px"]) * k, None
    if g.get("mean_px") in (None, ""):
        return None, None
    mean = c["v0"] + (c["p0"] - g["mean_px"]) * k
    err = None if g.get("err_px") in (None, "") else abs(g["err_px"] * k)
    return mean, err


def main():
    tol_m = float(sys.argv[1]) if len(sys.argv) > 1 else 0.05
    tol_d = float(sys.argv[2]) if len(sys.argv) > 2 else 0.10
    d1, d2, r1, d3 = load("D1"), load("D2"), load("R1"), load("D3")

    rows, cvs, flagged = [], [], []
    for gid, g in sorted(d1.items()):
        profiled_d1 = any(w in (g.get("note") or "").lower() for w in PROFILED)
        if gid in d3:
            src, rec = "D3", d3[gid]
        elif gid in r1:
            src, rec = "R1", r1[gid]
        elif profiled_d1:
            src, rec = "D1", g
        elif gid in d2:
            src, rec = "D2", d2[gid]
        else:
            src, rec = "D1", g

        if rec.get("excluded"):
            rows.append({
                "group_id": gid, "study_id": gid.split("_")[0],
                "source_pass": "D3", "mean": "", "dispersion": "",
                "dispersion_type": rec.get("dispersion_type", ""), "n": "",
                "unit": rec.get("unit", ""), "confidence": "",
                "figure_id": rec.get("figure_id", ""),
                "panel": rec.get("panel", ""),
                "flag": "excluded at adjudication"})
            continue
        mean, disp = value_of(rec)
        # a second profiled reading to check against
        other = None
        if src == "D3":
            other = None          # an adjudicated group needs no further check
        elif src == "R1" and profiled_d1:
            other = ("D1", g)
        elif src == "D1" and gid in d2:
            other = ("D2", d2[gid])
        elif src == "D2" and gid in r1:
            other = ("R1", r1[gid])
        note = ""
        if other:
            om, od = value_of(other[1])
            bad = []
            if mean and om and abs(mean - om) / abs(om) > tol_m:
                bad.append("mean")
            if disp and od and abs(disp - od) / abs(od) > tol_d:
                bad.append("dispersion")
            if bad:
                note = "adjudicate: %s differs from %s" % ("/".join(bad), other[0])
                flagged.append((gid, note))
        rows.append({
            "group_id": gid, "study_id": gid.split("_")[0], "source_pass": src,
            "mean": "" if mean is None else round(mean, 6),
            "dispersion": "" if disp is None else round(disp, 6),
            "dispersion_type": rec.get("dispersion_type", ""),
            "n": "" if rec.get("n") in (None, "") else rec["n"],
            "unit": rec.get("unit", ""),
            "confidence": rec.get("confidence_0_to_1", ""),
            "figure_id": rec.get("figure_id", ""), "panel": rec.get("panel", ""),
            "flag": note})
        if mean and disp and mean > 0:
            cvs.append(disp / mean)

    out = os.path.join(SR, "final_values.csv")
    with io.open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    by = {}
    for r in rows:
        by[r["source_pass"]] = by.get(r["source_pass"], 0) + 1
    nex = sum(1 for r in rows if r["flag"] == "excluded at adjudication")
    print("%d groups -> %s  (%d of them excluded at adjudication)"
          % (len(rows), out, nex))
    print("  by pass: %s" % by)
    print("  %d groups carry a dispersion" % len(cvs))
    if cvs:
        cvs.sort()
        q = lambda p: cvs[min(int(p * len(cvs)), len(cvs) - 1)]
        print("  CV  median %.3f  P10 %.3f  P90 %.3f  min %.3f  max %.3f"
              % (statistics.median(cvs), q(0.10), q(0.90), cvs[0], cvs[-1]))
    print("  %d groups to adjudicate on a disagreement between two profiled "
          "readings" % len(flagged))
    for gid, note in flagged:
        print("    %-12s %s" % (gid, note))


if __name__ == "__main__":
    main()
