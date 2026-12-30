"""23_open_capes_batch.py
Opens the next batch of pending articles in the PI's OWN default browser, through the CAPES/UDESC proxy
(the PI must be signed in to CAFe there). Nothing is downloaded by this script: the PI clicks "Download PDF"
on each tab, and 24_watch_downloads.py files the PDF automatically.
Order: priority A first, then B, by screen ID; skips articles already in data/raw/pdfs or already opened.
State (which articles were opened, and when) is kept in data/processed/capes_open_state.json.
Run:  python analysis/23_open_capes_batch.py            (next 10)
      python analysis/23_open_capes_batch.py --n 15     (next 15)
      python analysis/23_open_capes_batch.py --reopen   (re-open the last batch)
      python analysis/23_open_capes_batch.py --dry      (show the next batch, open nothing)
"""
import argparse, csv, json, os, time, webbrowser
from datetime import datetime

PROXY = "https://doi-org.ez74.periodicos.capes.gov.br/"
STATE = "data/processed/capes_open_state.json"
ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=10); ap.add_argument("--reopen", action="store_true"); ap.add_argument("--dry", action="store_true")
a = ap.parse_args()

need = {r["screen_id"]: r for r in csv.DictReader(open("data/processed/fulltext_needed.csv", encoding="utf-8"))}
strat = {r["screen_id"]: r["stratum"] for r in csv.DictReader(open("data/processed/fulltext_two_phase.csv", encoding="utf-8"))}
have = {f[:-4] for d in ("data/raw/pdfs", "data/raw/pdfs_oa") if os.path.isdir(d) for f in os.listdir(d) if f.endswith(".pdf")}
state = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {"opened": {}, "batches": []}

if a.reopen and state["batches"]:
    batch = state["batches"][-1]["ids"]
else:
    todo = sorted((s for s, r in need.items() if r["fulltext_route"] == "PI to obtain" and s not in have
                   and s not in state["opened"] and r["doi"] not in ("", "NA")), key=lambda s: (strat.get(s, "B"), s))
    batch = todo[: a.n]
    now = datetime.now().isoformat(timespec="seconds")
    for s in batch: state["opened"][s] = now
    state["batches"].append({"time": now, "ids": batch})
    if not a.dry: json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1)

for s in ([] if a.dry else batch):
    webbrowser.open_new_tab(PROXY + need[s]["doi"]); time.sleep(1.5)  # human pace, one tab at a time
left = sum(1 for s, r in need.items() if r["fulltext_route"] == "PI to obtain" and s not in have and s not in state["opened"])
print(f"{'Next batch (dry run)' if a.dry else 'Opened tabs'} ({len(batch)}): {', '.join(batch)}")
print(f"Not yet opened: {left}. Articles without DOI are not opened (see the Excel list).")
