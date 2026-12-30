"""37_compare_digitizations.py
Compares the two independent digitisations (D1_/D2_<id>.json, protocol amendment 2026-12-11) group by group.
Agreement: relative difference <= 5% for the mean and <= 10% for the dispersion (and both readable or both unreadable).
Groups outside these limits go to a third pass (list written to digitize_disagreements.csv).
Run: python analysis/37_compare_digitizations.py [--show]
"""
import csv, glob, json, os, re, statistics, sys

D = "data/processed/extraction/digitized"


def load(p):
    return json.loads(re.sub(r"^```(json)?|```$", "", open(p, encoding="utf-8").read().strip()).strip())


def num(v):
    try: return float(v)
    except Exception: return None


rows, rel_m, rel_d = [], [], []
sids = sorted({os.path.basename(p)[3:-5] for p in glob.glob(f"{D}/D1_*.json")} & {os.path.basename(p)[3:-5] for p in glob.glob(f"{D}/D2_*.json")})
ng = ok = 0
for sid in sids:
    a = {g["group_id"]: g for g in load(f"{D}/D1_{sid}.json").get("groups", [])}
    b = {g["group_id"]: g for g in load(f"{D}/D2_{sid}.json").get("groups", [])}
    for gid in sorted(set(a) | set(b)):
        x, y = a.get(gid, {}), b.get(gid, {})
        m1, m2, d1, d2 = num(x.get("mean")), num(y.get("mean")), num(x.get("dispersion_value")), num(y.get("dispersion_value"))
        ng += 1
        if m1 is None or m2 is None:
            agree = m1 is None and m2 is None; rm = rd = None
        else:
            rm = abs(m1 - m2) / max(abs(m1), abs(m2), 1e-9); rel_m.append(rm)
            rd = abs((d1 or 0) - (d2 or 0)) / max(abs(d1 or 0), abs(d2 or 0), 1e-9) if (d1 or d2) else 0.0
            if d1 is not None and d2 is not None: rel_d.append(rd)
            agree = rm <= 0.05 and rd <= 0.10
        ok += agree
        if not agree or "--show" in sys.argv:
            rows.append({"screen_id": sid, "group_id": gid, "D1_mean": m1, "D2_mean": m2, "D1_disp": d1, "D2_disp": d2,
                         "rel_diff_mean": None if rm is None else round(rm, 3), "rel_diff_disp": None if rd is None else round(rd, 3), "agree": agree})
with open("data/processed/extraction/digitize_disagreements.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "group_id", "D1_mean", "D2_mean", "D1_disp", "D2_disp", "rel_diff_mean", "rel_diff_disp", "agree"])
    w.writeheader(); w.writerows(r for r in rows if not r["agree"])
print(f"articles {len(sids)} | groups {ng} | agree {ok} ({ok / max(ng, 1):.0%})"
      + (f" | median rel. diff mean {statistics.median(rel_m):.1%}, dispersion {statistics.median(rel_d):.1%}" if rel_m and rel_d else ""))
if "--show" in sys.argv:
    for r in rows: print(r)
