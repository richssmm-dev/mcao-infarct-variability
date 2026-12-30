"""Turn the recorded pixel readings into values in the figure's own units.

Each reading in data/processed/sr_preprints/digitized/<pass>_<id>.json carries
the two axis calibration points, the pixel position of the group mean and the
pixel length of the error bar. The conversion is arithmetic and happens here,
not by eye, so a reader never writes a number in units - the same rule the main
sample's digitisation followed.

Writes data/processed/sr_preprints/digitized_values.csv.
"""
import csv, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "processed", "sr_preprints", "digitized")
OUT = os.path.join(ROOT, "data", "processed", "sr_preprints", "digitized_values.csv")
FIELDS = ["pass", "study_id", "group_id", "figure_id", "panel", "image", "page",
          "p0", "v0", "p1", "v1", "scale_per_px", "mean_px", "err_px",
          "n_points", "mean", "dispersion_value", "dispersion_type",
          "median", "q1", "q3", "range_low", "range_high", "n", "unit",
          "confidence_0_to_1", "note"]


def convert(g):
    """Return (units per pixel, mean, dispersion, n points read).

    Where the reader recorded the individual animals' points, the mean and the
    sample SD come from them: that is a direct reading and beats a bar whose
    error whisker is hidden behind the points, which is how these scatter-plus-
    bar figures are usually drawn.
    """
    c = g["calibration"]
    span_px = c["p0"] - c["p1"]
    span_v = c["v1"] - c["v0"]
    if span_px == 0:
        raise ValueError("calibration points share a pixel row")
    k = span_v / float(span_px)          # units per pixel, y grows downward

    # A box plot carries no mean and no SD. Record the five-number summary as
    # it is drawn and let the analysis decide how to use it; inventing a mean
    # here would hide that the paper never reported one.
    box = {k: g.get(k + "_px") for k in ("median", "q1", "q3", "lo", "hi")}
    if box["median"] not in (None, ""):
        vals = {k: (None if v in (None, "") else c["v0"] + (c["p0"] - v) * k2)
                for k, v in box.items()
                for k2 in (span_v / float(span_px),)}
        return k, None, None, 0, vals

    pts = g.get("points_px") or []
    if pts:
        if len(pts) < 2:
            raise ValueError("points_px needs at least two points")
        vals = [c["v0"] + (c["p0"] - p) * k for p in pts]
        m = sum(vals) / len(vals)
        sd = (sum((v - m) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
        return k, m, sd, len(vals), None
    if g.get("mean_px") in (None, ""):
        raise ValueError("neither points_px nor mean_px recorded")
    mean = c["v0"] + (c["p0"] - g["mean_px"]) * k
    # abs() wraps the product, not the pixel length: on a horizontal bar chart
    # the axis runs left to right, so k is negative and abs(err_px) * k would
    # report a negative SD.
    err = None if g.get("err_px") in (None, "") else abs(g["err_px"] * k)
    return k, mean, err, 0, None


def main():
    rows = []
    for f in sorted(glob.glob(os.path.join(SRC, "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        tag = os.path.basename(f).split("_")[0]
        for g in d["groups"]:
            rec = dict.fromkeys(FIELDS, "")
            try:
                k, mean, err, npts, box = convert(g)
            except Exception as exc:  # noqa: BLE001 - surfaced, not swallowed
                sys.exit("%s / %s: %s" % (f, g.get("group_id"), exc))
            c = g["calibration"]
            rec.update({
                "pass": tag, "study_id": d["screen_id"], "group_id": g["group_id"],
                "figure_id": g.get("figure_id", ""), "panel": g.get("panel", ""),
                "image": g.get("image", ""), "page": g.get("page", ""),
                "p0": c["p0"], "v0": c["v0"], "p1": c["p1"], "v1": c["v1"],
                "scale_per_px": round(k, 6),
                "mean_px": g.get("mean_px", ""), "err_px": g.get("err_px", ""),
                "n_points": npts or "",
                "mean": "" if mean is None else round(mean, 3),
                "dispersion_value": "" if err is None else round(err, 3),
                "median": "" if not box or box.get("median") is None else round(box["median"], 3),
                "q1": "" if not box or box.get("q1") is None else round(box["q1"], 3),
                "q3": "" if not box or box.get("q3") is None else round(box["q3"], 3),
                "range_low": "" if not box or box.get("lo") is None else round(box["lo"], 3),
                "range_high": "" if not box or box.get("hi") is None else round(box["hi"], 3),
                "dispersion_type": g.get("dispersion_type", ""),
                "n": g.get("n", ""), "unit": g.get("unit", ""),
                "confidence_0_to_1": g.get("confidence_0_to_1", ""),
                "note": g.get("note", ""),
            })
            rows.append(rec)
    if not rows:
        print("no readings yet"); return
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    import collections
    print("%d readings over %d groups, by pass: %s" % (
        len(rows), len({r["group_id"] for r in rows}),
        dict(collections.Counter(r["pass"] for r in rows))))


if __name__ == "__main__":
    sys.exit(main())
