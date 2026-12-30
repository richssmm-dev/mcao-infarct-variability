"""Compare the first and second digitisation passes on the drawn groups.

Reports, per field, how far apart the two readings are, and lists the groups
that disagree by more than a tolerance so they can be adjudicated. The
protocol amendment of 2026-12-25 sets the bar: if agreement on any field falls
below 0.80, the whole stratum is re-digitised.

The tolerances match the main sample's own comparison in
analysis/37_compare_digitizations.py: 5% relative difference on the mean and
10% on the dispersion. Agreement on a categorical field is plain concordance.

Usage: python analysis/92_compare_d1_d2.py [tol_mean] [tol_disp]
"""
import csv, json, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "processed", "sr_preprints")
OUT = os.path.join(SRC, "d1_d2_agreement.csv")


def load(pass_name):
    out = {}
    for r in csv.DictReader(open(os.path.join(SRC, "digitized_values.csv"), encoding="utf-8")):
        if r["pass"] == pass_name:
            out[r["group_id"]] = r
    return out


def blindness():
    """Which D2 readings were made without the first reading in mind."""
    out = {}
    for f in glob.glob(os.path.join(SRC, "digitized", "D2_*.json")):
        d = json.load(open(f, encoding="utf-8"))
        for g in d["groups"]:
            out[g["group_id"]] = d.get("blind", True)
    return out


def rel(a, b):
    try:
        x, y = float(a), float(b)
    except (TypeError, ValueError):
        return None
    m = (abs(x) + abs(y)) / 2
    return None if m == 0 else abs(x - y) / m


def main():
    tol_m = float(sys.argv[1]) if len(sys.argv) > 1 else 0.05
    tol_d = float(sys.argv[2]) if len(sys.argv) > 2 else 0.10
    d1, d2 = load("D1"), load("D2")
    blind = blindness()
    rows = []
    for gid in sorted(d2):
        if gid not in d1:
            continue
        a, b = d1[gid], d2[gid]
        rows.append({
            "group_id": gid, "study_id": a["study_id"], "blind": blind.get(gid, True),
            "d1_mean": a["mean"], "d2_mean": b["mean"], "rel_mean": rel(a["mean"], b["mean"]),
            "d1_disp": a["dispersion_value"], "d2_disp": b["dispersion_value"],
            "rel_disp": rel(a["dispersion_value"], b["dispersion_value"]),
            "d1_type": a["dispersion_type"], "d2_type": b["dispersion_type"],
            "type_same": a["dispersion_type"] == b["dispersion_type"],
            "d1_n": a["n"], "d2_n": b["n"], "n_same": a["n"] == b["n"],
        })
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ["group_id"])
        w.writeheader(); w.writerows(rows)

    def report(label, subset):
        if not subset:
            return
        print("\n%s (%d groups)" % (label, len(subset)))
        for fld, key, tol in (("mean", "rel_mean", tol_m), ("dispersion", "rel_disp", tol_d)):
            vals = [r[key] for r in subset if r[key] is not None]
            if not vals:
                continue
            ok = sum(1 for v in vals if v <= tol)
            vals_s = sorted(vals)
            print("  %-11s agreement %d/%d = %.3f   median diff %.1f%%  worst %.1f%%"
                  % (fld, ok, len(vals), ok / len(vals), 100 * vals_s[len(vals_s)//2],
                     100 * vals_s[-1]))
        for fld, key in (("disp type", "type_same"), ("n", "n_same")):
            ok = sum(1 for r in subset if r[key])
            print("  %-11s agreement %d/%d = %.3f" % (fld, ok, len(subset), ok / len(subset)))

    report("all read so far", rows)
    report("blind only", [r for r in rows if r["blind"]])
    bad = [r for r in rows if (r["rel_mean"] or 0) > tol_m or (r["rel_disp"] or 0) > tol_d
           or not r["type_same"] or not r["n_same"]]
    print("\n%d groups to adjudicate:" % len(bad))
    for r in sorted(bad, key=lambda r: -(r["rel_disp"] or 0)):
        print("  %-12s mean %s vs %s (%s)  disp %s vs %s (%s)  type %s/%s  n %s/%s"
              % (r["group_id"], r["d1_mean"], r["d2_mean"],
                 "-" if r["rel_mean"] is None else "%.1f%%" % (100*r["rel_mean"]),
                 r["d1_disp"], r["d2_disp"],
                 "-" if r["rel_disp"] is None else "%.1f%%" % (100*r["rel_disp"]),
                 r["d1_type"], r["d2_type"], r["d1_n"] or "-", r["d2_n"] or "-"))


if __name__ == "__main__":
    sys.exit(main())
