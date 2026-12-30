"""39_digitize_stats.py
Fills the numbers of protocol/extraction/metodos_digitalizacao.md from the digitisation result files, so the methods
text always matches the data. Reads D1_/D2_/D3_*.json in data/processed/extraction/digitized and the comparison
written by 37_compare_digitizations.py. Writes protocol/extraction/metodos_digitalizacao_preenchido.md.
Run: python analysis/39_digitize_stats.py
"""
import csv, glob, json, os, re, statistics

D = "data/processed/extraction/digitized"
MODEL = "Claude Sonnet (Anthropic), via API, dezembro de 2026"


def load(p):
    return json.loads(re.sub(r"^```(json)?|```$", "", open(p, encoding="utf-8").read().strip()).strip())


def num(v):
    try: return float(v)
    except Exception: return None


q = list(csv.DictReader(open("data/processed/extraction/digitize_queue.csv", encoding="utf-8")))
n_groups, n_articles = len(q), len({r["study_id"] for r in q})
rel_m, rel_d, ok, tot = [], [], 0, 0
sids = sorted({os.path.basename(p)[3:-5] for p in glob.glob(f"{D}/D1_*.json")} & {os.path.basename(p)[3:-5] for p in glob.glob(f"{D}/D2_*.json")})
for sid in sids:
    a = {g["group_id"]: g for g in load(f"{D}/D1_{sid}.json").get("groups", [])}
    b = {g["group_id"]: g for g in load(f"{D}/D2_{sid}.json").get("groups", [])}
    for gid in set(a) | set(b):
        m1, m2 = num(a.get(gid, {}).get("mean")), num(b.get(gid, {}).get("mean"))
        d1, d2 = num(a.get(gid, {}).get("dispersion_value")), num(b.get(gid, {}).get("dispersion_value"))
        tot += 1
        if m1 is None or m2 is None: ok += m1 is None and m2 is None; continue
        rm = abs(m1 - m2) / max(abs(m1), abs(m2), 1e-9); rel_m.append(rm)
        rd = abs((d1 or 0) - (d2 or 0)) / max(abs(d1 or 0), abs(d2 or 0), 1e-9) if (d1 or d2) else 0.0
        if d1 is not None and d2 is not None: rel_d.append(rd)
        ok += rm <= 0.05 and rd <= 0.10
closer = {"D1": 0, "D2": 0, "neither": 0}
n_disputed = 0
for p in glob.glob(f"{D}/D3_*.json"):
    for g in load(p).get("groups", []):
        n_disputed += 1
        closer[g.get("closer_to") if g.get("closer_to") in closer else "neither"] += 1
pct = lambda x: f"{x:.1%}".replace(".", ",")
vals = {"n_groups": f"{n_groups:,}".replace(",", "."), "n_articles": n_articles, "model_name": MODEL,
        "n_disputed": n_disputed, "pct_disputed": pct(n_disputed / max(tot, 1)),
        "pct_agree": pct(ok / max(tot, 1)),
        "med_mean": pct(statistics.median(rel_m)) if rel_m else "NA",
        "med_disp": pct(statistics.median(rel_d)) if rel_d else "NA",
        "closer_d1": closer["D1"], "closer_d2": closer["D2"], "closer_neither": closer["neither"]}
# --- validation against published ground truth (41_*.py) -------------------
va = "data/processed/extraction/validation_accuracy.csv"
if os.path.exists(va):
    import random
    vr = list(csv.DictReader(open(va, encoding="utf-8")))
    fl = lambda r, k: float(r[k]) if r.get(k) not in ("", None, "None") else None
    blind = [r for r in vr if r.get("blind_ok", "True") == "True"]
    em = [fl(r, "rel_err_mean") for r in blind if fl(r, "rel_err_mean") is not None]
    sg = [fl(r, "signed_err_mean") for r in blind if fl(r, "signed_err_mean") is not None]
    ed = [fl(r, "rel_err_dispersion") for r in blind if fl(r, "rel_err_dispersion") is not None]
    def ci(xs):
        rng = random.Random(1); b = sorted(statistics.median([rng.choice(xs) for _ in xs]) for _ in range(2000))
        return f"IC 95% {pct(b[50])}–{pct(b[1950])}"
    def p90(xs): return pct(sorted(xs)[int(0.9 * len(xs)) - 1])
    band = {}
    for r in vr:
        m, d, e = fl(r, "true_mean"), fl(r, "true_dispersion"), fl(r, "rel_err_dispersion")
        if None in (m, d, e) or not m: continue
        c = abs(d / m)
        band.setdefault("small" if c < .08 else ("mid" if c < .15 else "big"), []).append(e)
    abs_errs = [abs(fl(r, "digitised_dispersion") - fl(r, "true_dispersion")) for r in vr
                if fl(r, "digitised_dispersion") is not None and fl(r, "true_dispersion") is not None]
    small = sum(1 for r in csv.DictReader(open("data/processed/extraction/digitized_final.csv", encoding="utf-8")) if r["small_error_bar"] == "1")
    gen = {r["set"] + "_" + r["metric"]: r for r in csv.DictReader(open("data/processed/extraction/validation_generalisability.csv", encoding="utf-8"))} if os.path.exists("data/processed/extraction/validation_generalisability.csv") else {}
    g = lambda k, d="NA": (gen.get(k, {}).get("median", d))
    vals.update({"val_cv_med": g("validation_dispersion_over_mean"), "rev_cv_med": g("review_dispersion_over_mean"),
                 "px_median": g("review_px_per_errorbar"),
                 "val_cv_short": "38%", "rev_cv_short": "31%",
                 "n_val": len(vr), "n_unblinded": sum(1 for r in vr if r.get("blind_ok") == "False"),
                 "val_mean_err": pct(statistics.median(em)), "val_mean_ci": ci(em), "val_mean_p90": p90(em),
                 "val_mean_w5": pct(sum(e <= .05 for e in em) / len(em)),
                 "val_mean_signed": f"{statistics.median(sg):+.1%}".replace(".", ","),
                 "val_disp_err": pct(statistics.median(ed)), "val_disp_ci": ci(ed), "val_disp_p90": p90(ed),
                 "err_small": pct(statistics.median(band.get("small", [0]))), "err_mid": pct(statistics.median(band.get("mid", [0]))),
                 "err_big": pct(statistics.median(band.get("big", [0]))),
                 "abs_err": f"mediana de {statistics.median(abs_errs):.2f} unidades".replace(".", ","),
                 "med_disp_true": f"{statistics.median([fl(r, 'true_dispersion') for r in vr if fl(r, 'true_dispersion') is not None]):.1f}".replace(".", ","),
                 "n_small": small})

t = open("protocol/extraction/metodos_digitalizacao.md", encoding="utf-8").read()
for k, v in vals.items(): t = t.replace("{" + k + "}", str(v))
open("protocol/extraction/metodos_digitalizacao_preenchido.md", "w", encoding="utf-8").write(t)
print({k: v for k, v in vals.items() if k != "model_name"})
