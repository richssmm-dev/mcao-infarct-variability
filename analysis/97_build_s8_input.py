"""Assemble the preprint stratum into the shape the synthesis reads.

One row per eligible preprint control group, with the same column names the
main analysis dataset uses, so sensitivity analysis 8 can run the identical
model on the primary set plus these rows.

Where a group's value comes from is decided once, here, and the rule is the
one adjudication settled:

  * a group the adjudication excluded does not appear at all;
  * a group with a D3 record takes its mean, dispersion, type, n and unit from
    there, whether that record came from a reading or from the paper's text;
  * a digitised group takes the value analysis/95_final_values.py chose for it,
    which is always a reading made by threshold and row profile;
  * every other group keeps the number the extraction read out of the text.

The dispersion is left as the type the paper reports it in. Converting it to
an SD is the synthesis's job and it is done there, with the same function the
main dataset uses, so that nothing about the conversion can differ between the
two halves of S8.

Output: data/processed/sr_preprints/s8_input.csv
"""
import csv
import glob
import io
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = os.path.join(HERE, "data", "processed", "sr_preprints")
DIG = os.path.join(SR, "digitized")

COLS = ["study_id", "group_id", "set", "stratum", "species", "strain", "sex",
        "comorbidity_model", "occlusion_method", "permanent_or_transient",
        "occlusion_duration_min", "infarct_method", "assessment_timepoint_h",
        "edema_correction", "unit_reported", "unit_category", "n_allocated",
        "n_analyzed", "infarct_mean", "dispersion_value", "dispersion_type",
        "value_source", "weight", "confidence", "year", "server"]


def unit_category(text):
    """The extraction's own vocabulary, applied to the preprint unit strings."""
    t = (text or "").strip().lower()
    if not t or t == "na":
        return ""
    if "mm3" in t or "mm³" in t or "mm^3" in t:
        return "mm3"
    if "px2" in t or "mm2" in t or "mm²" in t:
        return "area_slice"
    pct = "%" in t or "per cent" in t or "percent" in t or "rate" in t
    if pct and "contralateral" in t:
        return "pct_hemisphere_contra"
    if pct and "ipsilateral" in t:
        return "pct_hemisphere_ipsi"
    if pct and ("brain" in t or "whole" in t or "total" in t or "overall" in t):
        return "pct_brain"
    if pct and "hemisphere" in t:
        return "pct_hemisphere_ipsi"
    if pct:
        return "pct_unspecified"
    if "ratio" in t:
        return "other"
    return ""                       # a bare "infarct volume" names no unit


def smallest_n(v):
    """A group size, or None. A paper that says 6-9 per group is taken at 6:
    the smaller number gives the group less weight, which is the same choice
    the adjudication made wherever a paper offered two."""
    if v in (None, "", "NA"):
        return None
    s = str(v).strip()
    try:
        return int(float(s))
    except ValueError:
        pass
    parts = [p for p in s.replace("to", "-").split("-") if p.strip()]
    try:
        return min(int(float(p)) for p in parts)
    except ValueError:
        return None


def norm_type(t):
    """Map a reading's dispersion label onto the vocabulary to_sd understands."""
    t = (t or "").strip().lower()
    if t.startswith("sem") or t == "se":
        return "sem"
    if t.startswith("sd"):
        return "sd"
    if "ci" in t.split() or "95% ci" in t:
        return "ci"
    if t in ("", "na", "none_reported", "unreadable_at_posted_resolution"):
        return ""
    return "unclear"


def load_pass(prefix):
    out = {}
    for f in sorted(glob.glob(os.path.join(DIG, prefix + "_*.json"))):
        for g in json.load(io.open(f, encoding="utf-8"))["groups"]:
            out[g["group_id"]] = g
    return out


def main():
    base = {r["group_id"]: r for r in csv.DictReader(
        io.open(os.path.join(SR, "preprint_groups.csv"), encoding="utf-8"))}
    final = {r["group_id"]: r for r in csv.DictReader(
        io.open(os.path.join(SR, "final_values.csv"), encoding="utf-8"))}
    d3 = load_pass("D3")

    rows, dropped = [], []
    for gid, b in sorted(base.items()):
        rec, mean, disp, dtype, n, unit, src, conf = None, None, None, None, None, None, None, None
        if gid in d3:
            rec = d3[gid]
            if rec.get("excluded"):
                dropped.append((gid, "excluded at adjudication")); continue
            src = "adjudicated"
        elif gid in final:
            f = final[gid]
            if f["flag"] == "excluded at adjudication":
                dropped.append((gid, "excluded at adjudication")); continue
            mean = f["mean"] or None
            disp = f["dispersion"] or None
            dtype = f["dispersion_type"]
            n = f["n"] or None
            unit = f["unit"]
            conf = f["confidence"] or None
            src = "figure (" + f["source_pass"] + ")"
        if rec is not None:
            # a D3 record either carries a value read off the page or one the
            # paper states in its text; value_of in 95_final_values prefers
            # the latter, and so does this
            if rec.get("mean_value") not in (None, ""):
                mean, disp = rec["mean_value"], rec.get("dispersion_value")
            else:
                c = rec["calibration"]
                k = (c["v1"] - c["v0"]) / float(c["p0"] - c["p1"])
                mean = c["v0"] + (c["p0"] - rec["mean_px"]) * k
                disp = (None if rec.get("err_px") in (None, "")
                        else abs(rec["err_px"] * k))
            dtype, n, unit = rec.get("dispersion_type"), rec.get("n"), rec.get("unit")
            conf = rec.get("confidence_0_to_1")
        if mean is None:                       # never digitised, never adjudicated
            mean = b["infarct_mean"] if b["infarct_mean"] not in ("", "NA") else None
            disp = b["dispersion_value"] if b["dispersion_value"] not in ("", "NA") else None
            dtype, n, unit = b["dispersion_type"], b["n_analyzed"], b["unit_reported"]
            src = "text"
        if n in (None, "", "NA"):
            # the reading recorded no group size; fall back to the extraction's
            n = b["n_analyzed"] if b["n_analyzed"] not in ("", "NA") else None
        n = smallest_n(n)
        if mean in (None, "") or disp in (None, "") or n is None:
            dropped.append((gid, "no mean, no dispersion or no n")); continue

        u = unit if unit not in (None, "") else b["unit_reported"]
        rows.append({
            "study_id": b["study_id"], "group_id": gid, "set": b["set"],
            "stratum": b["stratum"], "species": b["species"],
            "strain": b["strain"], "sex": b["sex"],
            "comorbidity_model": b["comorbidity_model"],
            "occlusion_method": b["occlusion_method"],
            "permanent_or_transient": b["permanent_or_transient"],
            "occlusion_duration_min": b["occlusion_duration_min"],
            "infarct_method": b["infarct_method"],
            "assessment_timepoint_h": b["assessment_timepoint_h"],
            "edema_correction": b["edema_correction"],
            "unit_reported": u, "unit_category": unit_category(u),
            "n_allocated": b["n_allocated"], "n_analyzed": n,
            "infarct_mean": mean, "dispersion_value": disp,
            "dispersion_type": norm_type(dtype),
            # The preprint stratum was sought in full; it is not part of the
            # two-phase draw that gave stratum B of the published universe its
            # weight of 4.5733, so every row here carries 1.
            "value_source": src, "weight": 1, "confidence": conf,
            "year": b["year"], "server": b["server"]})

    out = os.path.join(SR, "s8_input.csv")
    with io.open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader(); w.writerows(rows)

    from collections import Counter
    print("%d of %d preprint groups go into S8 -> %s"
          % (len(rows), len(base), out))
    print("  dropped: %s" % dict(Counter(r for _, r in dropped)))
    print("  value from: %s" % dict(Counter(
        r["value_source"].split(" ")[0] for r in rows)))
    print("  dispersion type: %s" % dict(Counter(
        r["dispersion_type"] or "(none)" for r in rows)))
    print("  unit category: %s" % dict(Counter(
        r["unit_category"] or "(none)" for r in rows)))
    print("  species: %s" % dict(Counter(r["species"] for r in rows)))
    print("  studies: %d" % len(set(r["study_id"] for r in rows)))


if __name__ == "__main__":
    main()
