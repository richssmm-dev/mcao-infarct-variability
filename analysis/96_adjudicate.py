"""Record a D3 adjudication: the decision, its reason, and any new value.

Every group that reached adjudication gets a line in
data/processed/sr_preprints/adjudication.csv, including the ones where the
decision is to change nothing — a decision not written down is a decision that
cannot be audited. Groups whose value changes also get a D3 record in
digitized/, which analysis/95_final_values.py prefers over every other pass.

A D3 record starts from whichever pass the value currently comes from, so the
calibration, panel and unit carry over unless the adjudication changes them.

Usage:
  python analysis/96_adjudicate.py <group_id> --issue "..." --decision "..." \\
      [--mean <px>] [--err <px>] [--type <t>] [--n <n|null>] [--unit "..."] \\
      [--p0 <px> --v0 <v> --p1 <px> --v1 <v>] [--conf <0..1>] [--no-change]

--no-change logs the decision and writes no D3 record.
"""
import csv
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = os.path.join(HERE, "data", "processed", "sr_preprints")
DIG = os.path.join(SR, "digitized")
LOG = os.path.join(SR, "adjudication.csv")
PROFILED = ("row profile", "profile", "threshold", "pixel run", "run of",
            "probe", "column profile")


def arg(name, cast=str, default=None):
    if name not in sys.argv:
        return default
    return cast(sys.argv[sys.argv.index(name) + 1])


def current(gid):
    """The record a value currently comes from, by the rule in 95_final_values."""
    sid = gid.split("_")[0]
    def get(prefix):
        f = os.path.join(DIG, "%s_%s.json" % (prefix, sid))
        if not os.path.exists(f):
            return None
        for g in json.load(io.open(f, encoding="utf-8"))["groups"]:
            if g["group_id"] == gid:
                return g
        return None
    d1, d2, r1 = get("D1"), get("D2"), get("R1")
    if r1:
        return r1, "R1"
    if d1 and any(w in (d1.get("note") or "").lower() for w in PROFILED):
        return d1, "D1"
    if d2:
        return d2, "D2"
    if d1:
        return d1, "D1"
    # No digitisation: this group's value came from the paper's own text, so
    # the base is the extraction row itself.
    src = os.path.join(SR, "preprint_groups.csv")
    for r in csv.DictReader(io.open(src, encoding="utf-8")):
        if r["group_id"] != gid:
            continue
        num = lambda v: None if v in ("", "NA", None) else float(v)
        return {"group_id": gid, "figure_id": r.get("figure_id") or "",
                "panel": r.get("group_label") or "",
                "mean_value": num(r.get("infarct_mean")),
                "dispersion_value": num(r.get("dispersion_value")),
                "dispersion_type": r.get("dispersion_type") or "",
                "n": None if r.get("n_analyzed") in ("", "NA", None)
                     else r["n_analyzed"],
                "unit": r.get("unit_reported") or "",
                "value_source": "text",
                "confidence_0_to_1": None}, "text"
    return None, None


def log(gid, issue, decision, effect):
    rows = []
    if os.path.exists(LOG):
        rows = [r for r in csv.DictReader(io.open(LOG, encoding="utf-8"))
                if r["group_id"] != gid]
    rows.append({"group_id": gid, "study_id": gid.split("_")[0],
                 "issue": issue, "decision": decision, "effect": effect})
    rows.sort(key=lambda r: r["group_id"])
    with io.open(LOG, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["group_id", "study_id", "issue",
                                          "decision", "effect"])
        w.writeheader(); w.writerows(rows)


def main():
    gid = sys.argv[1]
    issue, decision = arg("--issue"), arg("--decision")
    if not issue or not decision:
        print("--issue and --decision are both required"); return 1
    base, src = current(gid)
    if base is None:
        print("no reading for %s" % gid); return 1

    if "--exclude" in sys.argv:
        rec = dict(base)
        rec["excluded"] = True
        rec["note"] = "D3 adjudication, excluded. %s %s" % (issue, decision)
        sid = gid.split("_")[0]
        out = os.path.join(DIG, "D3_%s.json" % sid)
        if os.path.exists(out):
            doc = json.load(io.open(out, encoding="utf-8"))
            doc["groups"] = [g for g in doc["groups"] if g["group_id"] != gid]
        else:
            doc = {"screen_id": sid, "pass": "D3", "groups": []}
        doc["groups"].append(rec)
        doc["groups"].sort(key=lambda g: g["group_id"])
        io.open(out, "w", encoding="utf-8").write(
            json.dumps(doc, ensure_ascii=False, indent=1))
        log(gid, issue, decision, "excluded from the synthesis")
        print("%s  excluded" % gid)
        return 0

    if "--no-change" in sys.argv:
        log(gid, issue, decision, "no change; value stays with %s" % src)
        print("%s  logged, no change (value stays with %s)" % (gid, src))
        return 0

    rec = dict(base)
    if "--mean" in sys.argv:
        rec["mean_px"] = arg("--mean", float)
    if "--err" in sys.argv:
        v = arg("--err")
        rec["err_px"] = None if v in ("null", "") else float(v)
    if "--type" in sys.argv:
        rec["dispersion_type"] = arg("--type")
    if "--n" in sys.argv:
        v = arg("--n")
        rec["n"] = None if v in ("null", "NA", "") else int(v)
    if "--unit" in sys.argv:
        rec["unit"] = arg("--unit")
    if "--p0" in sys.argv:
        rec["calibration"] = {
            "axis": base["calibration"].get("axis", "y"),
            "p0": arg("--p0", float), "v0": arg("--v0", float),
            "p1": arg("--p1", float), "v1": arg("--v1", float),
            "scale": base["calibration"].get("scale", "linear")}
    if "--conf" in sys.argv:
        rec["confidence_0_to_1"] = arg("--conf", float)
    if "--mean-value" in sys.argv:
        # the paper states the number in its text: better than any pixel
        rec["mean_value"] = arg("--mean-value", float)
        rec["dispersion_value"] = arg("--disp-value", float)
        rec.pop("mean_px", None); rec.pop("err_px", None)
        rec.pop("points_px", None); rec.pop("median_px", None)
    rec["note"] = "D3 adjudication, from the %s reading. %s %s" % (
        src, issue, decision)

    sid = gid.split("_")[0]
    out = os.path.join(DIG, "D3_%s.json" % sid)
    if os.path.exists(out):
        doc = json.load(io.open(out, encoding="utf-8"))
        doc["groups"] = [g for g in doc["groups"] if g["group_id"] != gid]
    else:
        doc = {"screen_id": sid, "pass": "D3", "groups": []}
    doc["groups"].append(rec)
    doc["groups"].sort(key=lambda g: g["group_id"])
    io.open(out, "w", encoding="utf-8").write(
        json.dumps(doc, ensure_ascii=False, indent=1))

    def val(g):
        if g.get("mean_value") not in (None, ""):
            return float(g["mean_value"]), g.get("dispersion_value")
        if "calibration" not in g:
            return None, None
        c = g["calibration"]
        k = (c["v1"] - c["v0"]) / float(c["p0"] - c["p1"])
        if g.get("mean_px") in (None, ""):
            return None, None
        m = c["v0"] + (c["p0"] - g["mean_px"]) * k
        e = None if g.get("err_px") in (None, "") else abs(g["err_px"] * k)
        return m, e
    bm, be = val(base)
    nm, ne = val(rec)
    eff = "from %s: mean %s -> %s, dispersion %s -> %s" % (
        src,
        "-" if bm is None else "%.4g" % bm, "-" if nm is None else "%.4g" % nm,
        "-" if be is None else "%.4g" % be, "-" if ne is None else "%.4g" % ne)
    log(gid, issue, decision, eff)
    print("%s  %s" % (gid, eff))
    return 0


if __name__ == "__main__":
    sys.exit(main())
