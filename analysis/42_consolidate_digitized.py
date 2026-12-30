"""42_consolidate_digitized.py
Final digitised value per control group, from the two independent readings and the adjudication:
  D3_<id>.json (third pass) wins for the groups it covers; otherwise the mean of D1 and D2.
Groups read as unreadable by both passes are kept with null values and a reason.
A group is flagged small_error_bar when dispersion/mean < 0.08: the blind validation (41_*.py) showed a median
relative error of 10.7% for those against 1.4-2.7% for larger bars, because a short bar spans few pixels. Those
groups are re-read at high resolution (H pass, 44_*.py); H_<id>.json, when present, wins over everything else.
Output: data/processed/extraction/digitized_final.csv
Run: python analysis/42_consolidate_digitized.py
"""
import csv, glob, json, os, re, statistics

D = "data/processed/extraction/digitized"
H = "data/processed/extraction/digitized_hires"
S = "data/processed/extraction/digitized_screened"  # implausibility screen (46_*.py): third reading, wins over all


def load(p):
    return json.loads(re.sub(r"^```(json)?|```$", "", open(p, encoding="utf-8").read().strip()).strip())


def num(v):
    try: return float(str(v).replace(",", "."))
    except Exception: return None


q = {r["group_id"]: r for r in csv.DictReader(open("data/processed/extraction/digitize_queue.csv", encoding="utf-8"))}
read = {}  # group_id -> {pass: group dict}
for pas, folder in (("D1", D), ("D2", D), ("D3", D), ("H", H), ("S", S)):
    for p in glob.glob(f"{folder}/{pas}_*.json"):
        try: doc = load(p)
        except Exception: continue
        for g in doc.get("groups", []):
            if g.get("group_id"): read.setdefault(g["group_id"], {})[pas] = g

rows = []
for gid, meta in sorted(q.items()):
    r = read.get(gid, {})
    src, mean, disp, dtype, note = "", None, None, "", ""
    if "S" in r:
        g = r["S"]; src = "screened_" + (g.get("verdict") or "checked")
        mean, disp = num(g.get("mean")), num(g.get("dispersion_value"))
        if g.get("value_source") in ("text", "table"): src = "published_" + g["value_source"]  # a printed number beats a digitised one
    elif "H" in r: src, g = "hires", r["H"]; mean, disp = num(g.get("mean")), num(g.get("dispersion_value"))
    elif "D3" in r: src, g = "adjudicated", r["D3"]; mean, disp = num(g.get("mean")), num(g.get("dispersion_value"))
    elif "D1" in r or "D2" in r:
        ms = [num(r[k].get("mean")) for k in ("D1", "D2") if k in r]
        ds = [num(r[k].get("dispersion_value")) for k in ("D1", "D2") if k in r]
        ms, ds = [x for x in ms if x is not None], [x for x in ds if x is not None]
        mean = statistics.mean(ms) if ms else None
        disp = statistics.mean(ds) if ds else None
        src = "mean_of_two" if len(ms) == 2 else ("single_reading" if ms else "unreadable")
        g = r.get("D1") or r.get("D2")
    else:
        g, src = {}, "not_digitised"
    for k in ("S", "D3", "H", "D1", "D2"):
        if k in r and r[k].get("dispersion_type"): dtype = r[k]["dispersion_type"]; break
    for k in ("S", "H", "D3", "D1", "D2"):
        if k in r and r[k].get("note"): note = r[k]["note"][:160]; break
    # a reading taken from an upsampled low-resolution image carries no more information than the native pixels:
    # when the digitiser disclosed upsampling and the native resolution is below ~8 px, the dispersion is dropped
    up = re.search(r"(\d+(?:\.\d+)?)\s*native px|=\s*~?(\d+(?:\.\d+)?)\s*native", note or "", re.I)
    upsampled = bool(re.search(r"upsampl", note or "", re.I))
    native_px = float(up.group(1) or up.group(2)) if up else None
    if upsampled and disp is not None and (native_px is None or native_px < 8):
        disp, note = None, (note + " | DISPERSAO DESCARTADA: leitura em imagem ampliada, resolucao nativa insuficiente")[:240]
    small = bool(mean and disp is not None and abs(disp / mean) < 0.08)
    rows.append({"group_id": gid, "study_id": meta["study_id"], "set": meta["set"], "figure_id": meta.get("figure_id", ""),
                 "digitised_mean": None if mean is None else round(mean, 4),
                 "digitised_dispersion": None if disp is None else round(disp, 4),
                 "dispersion_type": dtype or meta.get("dispersion_type", ""), "unit_reported": meta.get("unit_reported", ""),
                 "n_analyzed": meta.get("n_analyzed", ""), "value_source": src, "digitized_flag": 1,
                 "small_error_bar": int(small), "hires_done": int("H" in r), "upsampled_flag": int(upsampled), "note": note})
with open("data/processed/extraction/digitized_final.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
ok = [r for r in rows if r["digitised_mean"] is not None]
print(f"groups: {len(rows)} | with value {len(ok)} | adjudicated {sum(r['value_source'] == 'adjudicated' for r in rows)}"
      f" | mean of two {sum(r['value_source'] == 'mean_of_two' for r in rows)} | unreadable/missing {len(rows) - len(ok)}"
      f" | small error bar {sum(r['small_error_bar'] for r in rows)} (hires done {sum(r['hires_done'] for r in rows)})")
print("  screened:", sum(r["value_source"].startswith("screened") for r in rows),
      "| replaced by a published number:", sum(r["value_source"].startswith("published") for r in rows))
