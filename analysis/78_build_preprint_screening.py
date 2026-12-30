#!/usr/bin/env python3
"""78_build_preprint_screening.py  (sensitivity analysis 8, protocol item 12.6)

Item 12.6 pre-specifies "including preprints" as sensitivity analysis 8. It was never run: the 251 preprints
were set aside when the sampling universe was defined (protocol item 8) and never screened, and the code's S8
did something else under that number. The audit on 2026-12-25 found the substitution.

All 251 pass every other universe filter - they are within 2000-2025, indexed in PubMed or Europe PMC, and
pass the automated title/abstract rule - so they were excluded by publication status alone. All have an
abstract and a DOI, and being preprints they are open access, which is why this is worth doing: the
retrieval cost that justified the two-phase design for the published literature does not apply here.

This builds the screening batches and prompts in exactly the format used for the main sample
(data/processed/sr_main/), with the same protocol text verbatim and the same two independent reviewers, so
the preprint stratum is screened under identical rules rather than looser ones.

Writes: data/processed/sr_preprints/batches/*.txt and prompts_ta/*.txt
Run: python analysis/78_build_preprint_screening.py
"""
import csv, re, textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, DEST = ROOT / "data/processed/sr_main", ROOT / "data/processed/sr_preprints"
(DEST / "batches").mkdir(parents=True, exist_ok=True)
(DEST / "prompts_ta").mkdir(parents=True, exist_ok=True)

with open(ROOT / "data/processed/preprints_set_aside.csv", encoding="utf-8-sig") as fh:
    recs = list(csv.DictReader(fh))

BATCH = 42
batches = [recs[i:i + BATCH] for i in range(0, len(recs), BATCH)]

def wrap(label, text, width=130):
    body = re.sub(r"\s+", " ", (text or "").strip())
    if not body: return f"{label}: (none)\n"
    lines = textwrap.wrap(body, width, initial_indent="", subsequent_indent="    ")
    return f"{label}: " + "\n".join(lines) + "\n"

for bi, b in enumerate(batches, 1):
    name = f"p{bi:03d}"
    out = [f"BATCH {name} -- {len(b)} records: {b[0]['screen_id']} .. {b[-1]['screen_id']}\n"]
    for r in b:
        ptype = (r.get("pub_types") or "Preprint").strip() or "Preprint"
        out.append(f"\n### {r['screen_id']} | {r.get('year','')} | {ptype} | Lang: {r.get('language') or 'English'}\n")
        out.append(wrap("TI", r.get("title")))
        out.append(wrap("AB", r.get("abstract")))
    out.append("\n=== END OF BATCH\n")
    (DEST / "batches" / f"{name}.txt").write_text("".join(out), encoding="utf-8")

# The protocol text is taken verbatim from the main screening prompts, so the preprint stratum is judged by
# the same rules. Only the TASK block changes, because it names a different batch file.
for rev in ("A", "B"):
    src = (SRC / "prompts_ta_main" / f"{rev}_b002.txt").read_text(encoding="utf-8")
    head = src[:src.index("\nTASK\n")]
    for bi, b in enumerate(batches, 1):
        name = f"p{bi:03d}"
        task = (
            "\nTASK\n"
            f"Use only the Read tool, on this file: {(DEST / 'batches' / (name + '.txt')).as_posix()}\n"
            "Read the whole file in one call (offset=1, limit=900). Only if the tool reports that the file is "
            "too large, read it in parts (limit=450: offset=1, then offset=451, and so on) until you have seen "
            'the line "=== END OF BATCH". Each record starts with a header line '
            '"### Pxxxxx | year | type | Lang: ...".\n'
            f"The batch contains {len(b)} records, IDs {b[0]['screen_id']} to {b[-1]['screen_id']}. Return "
            f"exactly {len(b)} decisions, one per record, none skipped and none invented, as objects "
            "{id, d, code, why}.\n"
            "These records are preprints. Publication status is NOT a reason to exclude them: code E1 covers "
            "reviews, editorials, comments and conference abstracts, not preprints of original studies. Judge "
            "each one on the same criteria as any other record.\n"
            'Return them through the StructuredOutput tool. If that tool is not available, reply with only '
            'the JSON object {"decisions": [...]}.\n')
        (DEST / "prompts_ta" / f"{rev}_{name}.txt").write_text(head + task, encoding="utf-8")

print(f"{len(recs)} preprints in {len(batches)} batches of up to {BATCH}")
print(f"  batches: {(DEST / 'batches').relative_to(ROOT)}")
print(f"  prompts: {len(batches) * 2} files in {(DEST / 'prompts_ta').relative_to(ROOT)}")
print(f"  first batch: {batches[0][0]['screen_id']}..{batches[0][-1]['screen_id']}, "
      f"last: {batches[-1][0]['screen_id']}..{batches[-1][-1]['screen_id']}")
