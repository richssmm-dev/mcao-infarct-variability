"""03_pilot_yield.py
Pilot yield parameters (protocol item 9.4) from the full-text screening and the dual pilot extraction.

Inputs : data/processed/sr_pilot/ft_decisions.json, id_map.csv, data/processed/pilot_sample.csv,
         data/processed/sr_pilot/results_extract/{X,Y}NN.json (two independent extractors)
Outputs: reports/01_pilot_yield.csv (one row per parameter), reports/01_pilot_extraction_agreement.csv,
         data/processed/sr_pilot/pilot_extraction_long.csv (one row per group per extractor)
Run from the project root: python -I analysis/03_pilot_yield.py
"""
import csv, glob, json, math, os, statistics as st
from collections import Counter

W = "data/processed/sr_pilot"
UNIVERSE_SIZE = {"A": 6927, "F_minus_A": 9169}   # unique PubMed records 2000-2025 (2026-11-12)

def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)

ft = json.load(open(f"{W}/ft_decisions.json", encoding="utf-8"))
idm = {r["id"]: r["pmid"] for r in csv.DictReader(open(f"{W}/id_map.csv", encoding="utf-8"))}
uni = {r["pmid"]: r["universe"] for r in csv.DictReader(open("data/processed/pilot_sample.csv", encoding="utf-8"))}
u_of = {rid: uni[idm[rid]] for rid in ft}

rows = []
def add(param, universe, k, n, note=""):
    p, lo, hi = wilson(k, n)
    rows.append({"parameter": param, "universe": universe, "k": k, "n": n,
                 "estimate": round(p, 3), "ci95_low": round(lo, 3), "ci95_high": round(hi, 3), "note": note})

# 1. Full-text eligibility (unclear counted as not eligible; reported separately)
for u in ("A", "F_minus_A"):
    ids = [r for r in ft if u_of[r] == u]
    inc = sum(ft[r]["final"]["d"] == "include" for r in ids)
    unc = sum(ft[r]["final"]["d"] == "unclear" for r in ids)
    add("ft_eligible", u, inc, len(ids), f"{unc} unclear counted as not eligible")

# 2. Extraction: load both extractors
ext = {"X": {}, "Y": {}}
for f in sorted(glob.glob(f"{W}/results_extract/*.json")):
    role = os.path.basename(f)[0]
    for a in json.load(open(f, encoding="utf-8"))["articles"]:
        ext[role][a["id"]] = a
both = sorted(set(ext["X"]) & set(ext["Y"]))
missing = sorted(set(r for r in ft if ft[r]["final"]["d"] == "include") - set(both))

long_rows = []
for role in "XY":
    for rid, a in ext[role].items():
        for g in a.get("groups", []):
            long_rows.append({"extractor": role, "id": rid, "universe": u_of.get(rid, ""), **{k: g.get(k, "") for k in
                ("label", "species", "occlusion", "transient_or_permanent", "occlusion_min", "unit_category",
                 "dispersion_type", "value_source", "n_reported_how", "where")}})
with open(f"{W}/pilot_extraction_long.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(long_rows[0].keys()) if long_rows else ["extractor"])
    w.writeheader(); w.writerows(long_rows)

# 3. Groups per eligible study: mean of the two extractors per article, then averaged
gps = [(ext["X"][r]["n_eligible_control_groups"] + ext["Y"][r]["n_eligible_control_groups"]) / 2 for r in both]
if gps:
    rows.append({"parameter": "control_groups_per_eligible_study", "universe": "both", "k": "", "n": len(gps),
                 "estimate": round(st.mean(gps), 2), "ci95_low": round(st.mean(gps) - 1.96 * st.stdev(gps) / math.sqrt(len(gps)), 2),
                 "ci95_high": round(st.mean(gps) + 1.96 * st.stdev(gps) / math.sqrt(len(gps)), 2),
                 "note": f"median {st.median(gps)}; range {min(gps)}-{max(gps)}; mean of extractors X and Y"})

# 4. Group-level reporting characteristics (pooled over both extractors, each group counted once per extractor)
def group_prop(field, values, label):
    allg = [g for r in long_rows]  # placeholder to keep names short
    gs = long_rows
    k = sum(g[field] in values for g in gs)
    add(label, "both", k, len(gs), "group-level, both extractors pooled")
if long_rows:
    group_prop("dispersion_type", {"unclear"}, "dispersion_type_unclear")
    group_prop("dispersion_type", {"SEM"}, "dispersion_type_SEM")
    group_prop("dispersion_type", {"SD"}, "dispersion_type_SD")
    group_prop("value_source", {"figure"}, "value_only_in_figure")
    group_prop("n_reported_how", {"range", "derivable", "not_reported"}, "n_not_exact")
    for uc in ("mm3", "pct_hemisphere", "pct_brain", "area_slice", "other"):
        group_prop("unit_category", {uc}, f"unit_{uc}")

# 5. Study-level: mortality / exclusions reported (an article counts as reporting if both extractors agree; disagreements listed)
for field in ("mortality_reported", "exclusions_reported"):
    agree = [r for r in both if ext["X"][r][field] == ext["Y"][r][field]]
    k = sum(ext["X"][r][field] in ("yes", "zero_stated") for r in agree)
    add(field, "both", k, len(agree), f"{len(both) - len(agree)} articles where extractors disagree excluded")

with open("reports/01_pilot_yield.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

# 6. Agreement X vs Y (article level)
agr = []
for field in ("n_eligible_control_groups", "mortality_reported", "exclusions_reported"):
    same = sum(ext["X"][r][field] == ext["Y"][r][field] for r in both)
    agr.append({"field": field, "articles": len(both), "agree": same, "pct": round(same / len(both), 3) if both else ""})
# first-group fields (only where both list at least one group)
for field in ("dispersion_type", "value_source", "unit_category", "species", "occlusion"):
    pairs = [(ext["X"][r]["groups"][0].get(field), ext["Y"][r]["groups"][0].get(field)) for r in both
             if ext["X"][r].get("groups") and ext["Y"][r].get("groups")]
    same = sum(a == b for a, b in pairs)
    agr.append({"field": f"first_group.{field}", "articles": len(pairs), "agree": same, "pct": round(same / len(pairs), 3) if pairs else ""})
with open("reports/01_pilot_extraction_agreement.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["field", "articles", "agree", "pct"]); w.writeheader(); w.writerows(agr)

# 7. Projection of eligible control groups for candidate designs
el = {r["universe"]: r for r in rows if r["parameter"] == "ft_eligible"}
g = next((r for r in rows if r["parameter"] == "control_groups_per_eligible_study"), None)
print("Eligibility:", {u: (el[u]["estimate"], el[u]["ci95_low"], el[u]["ci95_high"]) for u in el})
print("Groups per study:", g and (g["estimate"], g["ci95_low"], g["ci95_high"]))
if g:
    pF = (UNIVERSE_SIZE["A"] * el["A"]["estimate"] + UNIVERSE_SIZE["F_minus_A"] * el["F_minus_A"]["estimate"]) / sum(UNIVERSE_SIZE.values())
    print(f"Eligible fraction in union universe F (16,096): {pF:.3f}")
    print(f"Share of eligible studies found only without the outcome block: "
          f"{UNIVERSE_SIZE['F_minus_A'] * el['F_minus_A']['estimate'] / (UNIVERSE_SIZE['A'] * el['A']['estimate'] + UNIVERSE_SIZE['F_minus_A'] * el['F_minus_A']['estimate']):.2f}")
    for univ, p in (("A", el["A"]["estimate"]), ("F", pF)):
        for target in (800, 1500, 2000):
            n_rec = target / (p * g["estimate"])
            print(f"universe {univ}: records to sample for {target} control groups = {math.ceil(n_rec)}")
print("Articles with both extractions:", len(both), " missing:", missing)
for a in agr:
    print(a)
