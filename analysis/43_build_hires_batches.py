"""43_build_hires_batches.py
High-resolution re-reading of the dispersion for groups whose error bar is short (dispersion/mean < 0.08).
Reason (blind validation, 41_*.py): for those groups the median relative error of the dispersion was 10.7%, against
1.4-2.7% for longer bars, because a short bar spans few pixels at 200 dpi. Re-reading at 600 dpi with a tight crop
multiplies the pixels per bar and should bring the error down. The mean is re-read in the same pass (same crop).
Output: data/processed/extraction/hires_batches.json (keys H_NNN); results go to data/processed/extraction/digitized_hires
Run: python analysis/43_build_hires_batches.py [--batch 4]
"""
import csv, glob, json, os, sys

B = int(sys.argv[sys.argv.index("--batch") + 1]) if "--batch" in sys.argv else 4
ROOT = os.path.abspath(".").replace("\\", "/")
OUT = f"{ROOT}/data/processed/extraction/digitized_hires"
os.makedirs(OUT, exist_ok=True)
Q = json.load(open("data/processed/extraction/queue_v2.json", encoding="utf-8"))
files = {x["screen_id"]: x["file"] for p in Q.values() for x in p}
prev = {g["group_id"]: g for p in glob.glob("data/processed/extraction/digitized/D*_*.json")
        for g in json.load(open(p, encoding="utf-8")).get("groups", []) if g.get("group_id")}

by_art = {}
for r in csv.DictReader(open("data/processed/extraction/digitized_final.csv", encoding="utf-8")):
    if r["small_error_bar"] != "1" or r["hires_done"] == "1": continue
    sid = r["study_id"]
    f = files.get(sid, "")
    src = f if f.endswith(".pdf") else (f"{ROOT}/data/raw/figures/{sid}" if glob.glob(f"data/raw/figures/{sid}/*") else "")
    if not src: continue
    p = prev.get(r["group_id"], {})
    by_art.setdefault(sid, {"screen_id": sid, "source": src, "out": f"{OUT}/H_{sid}.json", "groups": []})["groups"].append(
        {"group_id": r["group_id"], "figure_id": r["figure_id"], "unit_reported": r["unit_reported"],
         "previous_mean": r["digitised_mean"], "previous_dispersion": r["digitised_dispersion"],
         "previous_image": p.get("image", ""), "previous_page": p.get("page", "")})
items = [v for v in by_art.values() if not os.path.exists(v["out"])]
batches = {f"H_{i // B + 1:03d}": items[i:i + B] for i in range(0, len(items), B)}
json.dump(batches, open("data/processed/extraction/hires_batches.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"groups with a short error bar: {sum(len(v['groups']) for v in by_art.values())} in {len(by_art)} articles"
      f" | to do: {len(items)} articles | batches of {B}: {len(batches)}")
