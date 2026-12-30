"""29_compare_extractions.py
Compares the two independent extractions (E1_/E2_<screen_id>.json, protocol item 10.4) for every article that has both.
Article level: ft_decision, ft_code, number of primary control groups.
Group level (primary groups paired in order of n_analyzed, infarct_mean): infarct_mean, dispersion_value, n_analyzed,
dispersion_type, unit_category, value_source, occlusion_method, infarct_method, assessment_timepoint_h, species.
Numbers agree when equal after float conversion (relative difference < 0.5%). Nothing is changed in the result files.
Outputs: data/processed/extraction/compare_E1_E2.csv (one row per disagreement) and a summary on screen.
Also flags malformed JSON files (data/processed/extraction/malformed.csv).
"""
import csv, glob, json, os, re

RES = "data/processed/extraction/results"
NUM = ["infarct_mean", "dispersion_value", "n_analyzed", "assessment_timepoint_h"]
CAT = ["dispersion_type", "unit_category", "value_source", "occlusion_method", "infarct_method", "species"]


def load(p):
    try:
        t = open(p, encoding="utf-8").read().strip()
        t = re.sub(r"^```(json)?|```$", "", t).strip()
        return json.loads(t), ""
    except Exception as e:
        return None, f"{e.__class__.__name__}: {e}"[:120]


def num(v):
    try: return float(str(v).replace(",", "."))
    except Exception: return None


def same_num(a, b):
    x, y = num(a), num(b)
    if x is None or y is None: return x is None and y is None
    return x == y or abs(x - y) <= 0.005 * max(abs(x), abs(y))


rows, bad, arts = [], [], {"n": 0, "dec": 0, "code": 0, "ngroups": 0}
fields = {f: [0, 0] for f in NUM + CAT}
sids = sorted({os.path.basename(p)[3:-5] for p in glob.glob(f"{RES}/E1_R*.json")} & {os.path.basename(p)[3:-5] for p in glob.glob(f"{RES}/E2_R*.json")})
for sid in sids:
    a, ea = load(f"{RES}/E1_{sid}.json"); b, eb = load(f"{RES}/E2_{sid}.json")
    for e, tag in ((ea, "E1"), (eb, "E2")):
        if e: bad.append({"screen_id": sid, "extractor": tag, "error": e})
    if not a or not b: continue
    arts["n"] += 1
    for k, key in (("dec", "ft_decision"), ("code", "ft_code")):
        if a.get(key) == b.get(key): arts[k] += 1
        else: rows.append({"screen_id": sid, "level": "article", "group": "", "field": key, "E1": a.get(key), "E2": b.get(key)})
    ga = [g for g in a.get("groups", []) if g.get("measure_role", "primary") == "primary"]
    gb = [g for g in b.get("groups", []) if g.get("measure_role", "primary") == "primary"]
    if len(ga) == len(gb): arts["ngroups"] += 1
    else: rows.append({"screen_id": sid, "level": "article", "group": "", "field": "n_primary_groups", "E1": len(ga), "E2": len(gb)})
    key = lambda g: (num(g.get("infarct_mean")) or 0, num(g.get("n_analyzed")) or 0)
    for i, (x, y) in enumerate(zip(sorted(ga, key=key), sorted(gb, key=key)), 1):
        for f in NUM + CAT:
            ok = same_num(x.get(f), y.get(f)) if f in NUM else str(x.get(f, "")).strip().lower() == str(y.get(f, "")).strip().lower()
            fields[f][0] += ok; fields[f][1] += 1
            if not ok: rows.append({"screen_id": sid, "level": "group", "group": f"{i}: {x.get('group_label','')[:30]} / {y.get('group_label','')[:30]}", "field": f, "E1": x.get(f), "E2": y.get(f)})

with open("data/processed/extraction/compare_E1_E2.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "level", "group", "field", "E1", "E2"]); w.writeheader(); w.writerows(rows)
with open("data/processed/extraction/malformed.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "extractor", "error"]); w.writeheader(); w.writerows(bad)
n = arts["n"] or 1
print(f"articles with E1 and E2: {arts['n']} | decision agree {arts['dec']}/{n} | code agree {arts['code']}/{n} | same n primary groups {arts['ngroups']}/{n}")
for f, (ok, tot) in fields.items():
    if tot: print(f"  {f:24s} {ok}/{tot} ({ok / tot:.0%})")
print(f"disagreements: {len(rows)} -> data/processed/extraction/compare_E1_E2.csv | malformed files: {len(bad)}")
