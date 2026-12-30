"""33_build_final_dataset.py
Final extraction dataset (protocol item 10). Per article the final record is:
  R_<id>.json (reconciled third pass)  if it exists,
  else E1_<id>.json                     (E1 only, or E1 and E2 in full agreement on the compared fields).
Articles with E1/E2 disagreements but no R_ file yet are reported as 'pending_reconciliation' and left out.
Outputs (data/processed/extraction/):
  final_articles.csv   one row per article: set, stratum, weight, source, ft_decision, ft_code, ft_why, study fields
  final_groups.csv     one row per control group (included articles), with study_id = screen_id and group_id = <id>_gNN
  digitize_queue.csv   groups whose control value is only in a figure (value_source = figure) -> WebPlotDigitizer
  pi_check_sample.csv  random 20% of primary groups with a numeric value (seed 20261211) for the PI to check against the PDF
Run: python analysis/33_build_final_dataset.py
"""
import csv, json, os, random, re

RES = "data/processed/extraction/results"
OUT = "data/processed/extraction"
Q = json.load(open(f"{OUT}/queue_v2.json", encoding="utf-8"))
tp = {r["screen_id"]: r for r in csv.DictReader(open("data/processed/fulltext_two_phase.csv", encoding="utf-8"))}
dis = {r["screen_id"] for r in csv.DictReader(open(f"{OUT}/compare_E1_E2.csv", encoding="utf-8"))}


def load(p):
    t = re.sub(r"^```(json)?|```$", "", open(p, encoding="utf-8").read().strip()).strip()
    return json.loads(t)


arts, groups, pending = [], [], []
for part in ("main", "sensitivity"):
    for x in Q[part]:
        sid = x["screen_id"]
        if os.path.exists(f"{RES}/R_{sid}.json"): src = "reconciled"; d = load(f"{RES}/R_{sid}.json")
        elif sid in dis: pending.append(sid); continue
        elif os.path.exists(f"{RES}/E1_{sid}.json"):
            src = "E1+E2 agree" if os.path.exists(f"{RES}/E2_{sid}.json") else "E1 only"; d = load(f"{RES}/E1_{sid}.json")
        else: pending.append(sid); continue
        st = d.get("study", {}) or {}
        t = tp.get(sid, {})
        w = t.get("weight") or "1"
        arts.append({"screen_id": sid, "set": part, "stratum": x["stratum"], "weight": w if part == "main" else "1", "source": src,
                     "ft_decision": d.get("ft_decision", ""), "ft_code": d.get("ft_code", ""), "ft_why": d.get("ft_why", ""),
                     **{f"study_{k}": v for k, v in st.items()}, "n_groups": len(d.get("groups") or [])})
        for i, g in enumerate(d.get("groups") or [], 1):
            groups.append({"study_id": sid, "group_id": f"{sid}_g{i:02d}", "set": part, "stratum": x["stratum"], "source": src, **g})

def write(path, rows):
    keys = []
    for r in rows:
        for k in r:
            if k not in keys: keys.append(k)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rows)

write(f"{OUT}/final_articles.csv", arts)
write(f"{OUT}/final_groups.csv", groups)
dig = [g for g in groups if str(g.get("value_source", "")).lower() == "figure"]
write(f"{OUT}/digitize_queue.csv", [{k: g.get(k, "") for k in ("study_id", "group_id", "set", "group_label", "figure_id", "unit_reported", "n_analyzed", "dispersion_type", "page_or_section")} for g in dig])
num = [g for g in groups if g.get("measure_role", "primary") == "primary" and g.get("infarct_mean") not in (None, "")]
rng = random.Random(20261211)
chk = sorted(rng.sample(num, round(0.20 * len(num))), key=lambda g: g["group_id"]) if num else []
write(f"{OUT}/pi_check_sample.csv", [{k: g.get(k, "") for k in ("study_id", "group_id", "group_label", "infarct_mean", "dispersion_value", "dispersion_type", "n_analyzed", "unit_reported", "value_source", "table_or_figure_id", "page_or_section")} | {"PI_ok": "", "PI_note": ""} for g in chk])
inc = [a for a in arts if a["ft_decision"] == "include"]
print(f"articles final: {len(arts)} (main {sum(a['set'] == 'main' for a in arts)}) | include {len(inc)} | exclude {sum(a['ft_decision'] == 'exclude' for a in arts)} | unclear {sum(a['ft_decision'] == 'unclear' for a in arts)} | pending reconciliation {len(pending)}")
print(f"control groups: {len(groups)} | primary with numeric value {len(num)} | figure-only (to digitise) {len(dig)} | PI check sample {len(chk)}")
