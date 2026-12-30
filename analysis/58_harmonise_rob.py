"""58_harmonise_rob.py
Harmonises two things in the risk-of-bias files before they are analysed, and leaves an audit trail.

1. SEQUENCE GENERATION. Assessors split on identical evidence: a study that says only "animals were randomly
   assigned", with no method, was judged low risk by some and unclear by others (209 vs 512 at the time of
   writing). SYRCLE judges this domain low risk only when the method of generating the sequence is described
   (random number table or generator, computer, drawing lots, coin toss, sealed envelopes, block or permuted
   randomisation). The bare word "random" describes an intention, not a method. The rule applied here, uniformly:
       low  -> kept only if the recorded support mentions a method
       low  -> recoded to unclear otherwise
   The original judgement is preserved in `<domain>_original`, so the recoding can be undone or audited.
   The same rule is applied to allocation_concealment, where "randomly assigned" is likewise not evidence.

2. RETRACTED ARTICLES. A retracted article is excluded by the protocol as a publication type (code E1). Any study
   whose risk-of-bias file or notes flag a retraction is listed in retracted_studies.csv for removal from the
   analysis set; nothing is deleted here.

Output: the RB_*.json files are updated in place (with the original judgements kept), plus
        data/processed/analysis/rob_harmonisation_log.csv and data/processed/analysis/retracted_studies.csv
Run: python analysis/58_harmonise_rob.py [--dry]
"""
import csv, glob, json, os, re, sys

DRY = "--dry" in sys.argv
ROB = "data/processed/extraction/rob"
A = "data/processed/analysis"; os.makedirs(A, exist_ok=True)
METHOD = re.compile(r"random(ly)?[ -]?(number|digit|sequence|generat|table|list)|computer|coin|lot\b|lots\b|"
                    r"envelope|block|permut|randomizer|randomiser|excel|software|draw", re.I)
RETRACTED = re.compile(r"retract", re.I)
DOMAINS = ("sequence_generation", "allocation_concealment")

log, retr = [], []
for p in sorted(glob.glob(f"{ROB}/RB_*.json")):
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        log.append({"screen_id": os.path.basename(p), "domain": "", "from": "", "to": "", "reason": f"unreadable: {e.__class__.__name__}"})
        continue
    sid, syr, changed = d.get("screen_id", ""), d.get("syrcle") or {}, False
    blob = json.dumps(d, ensure_ascii=False)
    if RETRACTED.search(blob):
        retr.append({"screen_id": sid, "evidence": RETRACTED.search(blob).string[max(0, RETRACTED.search(blob).start() - 60):RETRACTED.search(blob).end() + 60][:160]})
    for dom in DOMAINS:
        g = syr.get(dom)
        if not isinstance(g, dict) or g.get("judgement") != "low": continue
        sup = g.get("support", "") or ""
        if METHOD.search(sup): continue
        g["original_judgement"] = "low"
        g["judgement"] = "unclear"
        g["support"] = (sup + " | recoded to unclear: no method of sequence generation described (harmonisation 2026-12-23)").strip()[:300]
        changed = True
        log.append({"screen_id": sid, "domain": dom, "from": "low", "to": "unclear", "reason": sup[:120]})
    if changed and not DRY:
        json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

with open(f"{A}/rob_harmonisation_log.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "domain", "from", "to", "reason"]); w.writeheader(); w.writerows(log)
with open(f"{A}/retracted_studies.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "evidence"]); w.writeheader(); w.writerows(retr)
print(f"{'DRY RUN: ' if DRY else ''}files: {len(glob.glob(f'{ROB}/RB_*.json'))} | recoded low -> unclear: {len(log)}"
      f" | retraction flags: {len(retr)} {[r['screen_id'] for r in retr][:10]}")
