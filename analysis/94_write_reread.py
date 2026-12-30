"""Record a hand-made programmatic re-reading of one group's whisker.

Companion to analysis/93_reread_dispersion.py, for the panels that script
declines: colour-coded neighbours, bars that do not stand on a baseline,
whiskers drawn without a cap, pages re-rendered since the first reading so
that its pixel coordinates no longer land on anything. The measurement is
still made by threshold and row profile; only the choice of which run is the
cap is made by the reader, and the note has to say what the profile showed.

Writes into the same R1 pass file as the automatic re-reader, keeping any
group already there, so one study can have both kinds of record.

Usage:
  python analysis/94_write_reread.py <group_id> --mean <px> --err <px> \\
      [--p0 <px> --v0 <v> --p1 <px> --v1 <v>] [--conf 0.85] --note "..."

Without the calibration flags the first reading's calibration is kept. Give
them when the page was re-rendered or the first reading got the axis wrong.
"""
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIG = os.path.join(HERE, "data", "processed", "sr_preprints", "digitized")


def arg(name, cast=str, default=None):
    if name not in sys.argv:
        return default
    return cast(sys.argv[sys.argv.index(name) + 1])


def main():
    gid = sys.argv[1]
    sid = gid.split("_")[0]
    src = os.path.join(DIG, "D1_%s.json" % sid)
    d1 = json.load(io.open(src, encoding="utf-8"))
    base = next((g for g in d1["groups"] if g["group_id"] == gid), None)
    if base is None:
        print("no D1 record for %s" % gid); return 1

    rec = dict(base)
    rec["mean_px"] = arg("--mean", float)
    rec["err_px"] = arg("--err", float)
    if "--p0" in sys.argv:
        rec["calibration"] = {
            "axis": base["calibration"].get("axis", "y"),
            "p0": arg("--p0", float), "v0": arg("--v0", float),
            "p1": arg("--p1", float), "v1": arg("--v1", float),
            "scale": base["calibration"].get("scale", "linear")}
    rec["confidence_0_to_1"] = arg("--conf", float, 0.85)
    note = arg("--note")
    if not note:
        print("a note is required: say what the row profile showed"); return 1
    rec["note"] = note
    if "--type" in sys.argv:
        rec["dispersion_type"] = arg("--type")
    if "--n" in sys.argv:
        v = arg("--n")
        rec["n"] = None if v in ("null", "NA", "") else int(v)

    out = os.path.join(DIG, "R1_%s.json" % sid)
    if os.path.exists(out):
        doc = json.load(io.open(out, encoding="utf-8"))
        doc["groups"] = [g for g in doc["groups"] if g["group_id"] != gid]
    else:
        doc = {"screen_id": sid, "pass": "R1", "groups": []}
    doc["groups"].append(rec)
    doc["groups"].sort(key=lambda g: g["group_id"])
    io.open(out, "w", encoding="utf-8").write(
        json.dumps(doc, ensure_ascii=False, indent=1))

    c = rec["calibration"]
    k = (c["v1"] - c["v0"]) / float(c["p0"] - c["p1"])
    cb = base["calibration"]
    kb = (cb["v1"] - cb["v0"]) / float(cb["p0"] - cb["p1"])
    print("%s  mean %.4g (was %.4g)  dispersion %.4g (was %.4g)  %+.0f%%"
          % (gid,
             c["v0"] + (c["p0"] - rec["mean_px"]) * k,
             cb["v0"] + (cb["p0"] - base["mean_px"]) * kb,
             abs(rec["err_px"] * k), abs(base["err_px"] * kb),
             (abs(rec["err_px"] * k) / abs(base["err_px"] * kb) - 1) * 100))
    return 0


if __name__ == "__main__":
    sys.exit(main())
