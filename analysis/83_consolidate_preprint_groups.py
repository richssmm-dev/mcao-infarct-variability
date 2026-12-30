"""Consolidate the preprint extraction records into two tables.

  data/processed/sr_preprints/preprint_groups.csv   one row per control group
  data/processed/sr_preprints/digitize_queue.csv    the subset whose value is
                                                    only in a figure

Field names follow data/processed/extraction/final_groups.csv so these rows can
be appended to the main analysis set. Moderator fields the main dictionary
carries but this stratum does not extract are written as NA, not guessed.

The script refuses to write if a duplicate screen_id appears across the
extraction files, or if an eligible study has no groups.
"""
import csv, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "processed", "sr_preprints")
META = os.path.join(ROOT, "data", "processed", "preprints_set_aside.csv")
OUT = os.path.join(SRC, "preprint_groups.csv")
QUEUE = os.path.join(SRC, "digitize_queue.csv")

FIELDS = ["study_id", "group_id", "set", "stratum", "source", "group_label",
          "control_type", "species", "strain", "sex", "age_weeks", "weight_g",
          "comorbidity_model", "occlusion_method", "filament_type_coating",
          "occlusion_duration_min", "permanent_or_transient", "anesthetic_agent",
          "infarct_method", "assessment_timepoint_h", "edema_correction",
          "unit_reported", "n_allocated", "n_analyzed", "infarct_mean",
          "dispersion_value", "dispersion_type", "median", "range",
          "value_source", "figure_id", "table_or_figure_id", "page_or_section",
          "ambiguity_flag", "ambiguity_note", "doi", "year", "server"]
# extraction key -> output field, where the names differ
RENAME = {"permanence": "permanent_or_transient", "note": "ambiguity_note"}


def main():
    meta = {r["screen_id"]: r for r in csv.DictReader(open(META, encoding="utf-8"))}
    studies, seen = [], {}
    for f in sorted(glob.glob(os.path.join(SRC, "extraction", "*.json"))):
        for s in json.load(open(f, encoding="utf-8"))["studies"]:
            sid = s["screen_id"]
            if sid in seen:
                sys.exit("duplicate screen_id %s in %s and %s" % (sid, seen[sid], f))
            seen[sid] = f
            studies.append(s)

    rows, queue = [], []
    for s in studies:
        if s.get("eligible") is not True:
            continue
        groups = s.get("groups") or []
        if not groups:
            sys.exit("eligible study %s has no groups" % s["screen_id"])
        m = meta[s["screen_id"]]
        for i, g in enumerate(groups, 1):
            rec = dict.fromkeys(FIELDS, "NA")
            rec.update({
                "study_id": s["screen_id"],
                "group_id": "%s_g%02d" % (s["screen_id"], i),
                "set": "preprint_sensitivity", "stratum": "preprint",
                "source": "E1 only",
                "doi": m["doi"], "year": m["year"], "server": m["journal"],
            })
            for src in (s, g):
                for k, v in src.items():
                    if k in ("screen_id", "groups", "eligible", "why",
                             "resolve_by", "duplicate_of", "code"):
                        continue
                    key = RENAME.get(k, k)
                    if key in rec:
                        rec[key] = v
            rows.append(rec)
            if g.get("value_source") == "figure":
                queue.append({
                    "study_id": s["screen_id"], "group_id": rec["group_id"],
                    "set": "preprint_sensitivity", "group_label": rec["group_label"],
                    "figure_id": rec["figure_id"] if rec["figure_id"] != "NA"
                                 else rec["table_or_figure_id"],
                    "unit_reported": rec["unit_reported"],
                    "n_analyzed": rec["n_analyzed"],
                    "dispersion_type": rec["dispersion_type"],
                    "pdf": "data/raw/preprints/%s.pdf" % s["screen_id"],
                    "note": rec["ambiguity_note"],
                })

    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    with open(QUEUE, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(queue[0])); w.writeheader(); w.writerows(queue)

    have_value = sum(1 for r in rows if r["infarct_mean"] not in ("NA", ""))
    have_disp = sum(1 for r in rows if r["dispersion_value"] not in ("NA", ""))
    print("%d control groups from %d studies" % (
        len(rows), len({r["study_id"] for r in rows})))
    print("  mean already in hand: %d; dispersion already in hand: %d" % (have_value, have_disp))
    print("  queued for digitisation: %d" % len(queue))
    print("wrote %s and %s" % (os.path.relpath(OUT, ROOT), os.path.relpath(QUEUE, ROOT)))


if __name__ == "__main__":
    sys.exit(main())
