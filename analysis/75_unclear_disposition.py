#!/usr/bin/env python3
"""75_unclear_disposition.py  (phase 6, PI decision 2026-12-24)

The PRISMA diagram did not balance: 1,482 assessed at full text minus 392 excluded is 1,090 against 1,058
included. The 31 records carrying ft_decision "unclear" are the difference, and the PI ruled that they do not
all belong in the same box.

  not_retrieved    5 records whose file is not the article, or only part of it. No eligibility judgement was
                   ever possible, so in substance the full text was not retrieved.
  no_usable_data   26 eligible rodent MCAO studies with a control group whose data cannot be used. PRISMA 2020
                   separates studies included in the review from studies included in the synthesis, and these
                   belong in the first and not the second. Calling them exclusions would understate how much of
                   this literature is eligible but unusable, which is itself a result.

The split is written out per record with its reason, rather than being applied inside the figure script, so the
decision is auditable and the diagram can be rebuilt from it.

Output: data/processed/extraction/unclear_disposition.csv
Run: python analysis/75_unclear_disposition.py
"""
import csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = ROOT / "data/processed/extraction"

# The five are a judgement about the file we hold, not about the study, so they are named rather than matched.
NOT_RETRIEVED = {
    "R00027": "PDF holds only the cover page; the remaining pages are an unrelated glioma paper",
    "R00169": "file is the abstract only",
    "R00408": "PDF holds only pages 1-2; the results are absent",
    "R00553": "file is a Russian-language review, not the expected article",
    "R00112": "file does not correspond to the record",
}

def subgroup(why):
    w = (why or "").lower()
    if re.search(r"n (per .*)?not stated|n is never stated|n and dispersion|group n .*not stated"
                 r"|no per-genotype value or n", w):
        return "control group n never stated"
    if re.search(r"per-slice|surface|atrophy|given once for all|slice areas|pooled cortex", w):
        return "no comparable infarct volume reported"
    if re.search(r"only in fig|only in bar|bars|image absent|supplement|additional figure|absent from the supplied", w):
        return "value exists only in a figure or supplement that was not supplied"
    return "value not recoverable from the supplied text"

with open(E / "final_articles.csv", encoding="utf-8-sig") as fh:
    arts = [r for r in csv.DictReader(fh) if r.get("ft_decision") == "unclear"]

rows = []
for r in arts:
    sid = r["screen_id"]
    if sid in NOT_RETRIEVED:
        rows.append(dict(screen_id=sid, disposition="not_retrieved", subgroup="file is not the article",
                         reason=NOT_RETRIEVED[sid], set=r.get("set", ""), ft_why=(r.get("ft_why") or "").strip()))
    else:
        rows.append(dict(screen_id=sid, disposition="no_usable_data", subgroup=subgroup(r.get("ft_why")),
                         reason="eligible study; control-group data not usable",
                         set=r.get("set", ""), ft_why=(r.get("ft_why") or "").strip()))

dest = E / "unclear_disposition.csv"
with open(dest, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "disposition", "subgroup", "reason", "set", "ft_why"])
    w.writeheader(); w.writerows(sorted(rows, key=lambda r: (r["disposition"], r["subgroup"], r["screen_id"])))

from collections import Counter
print(f"{len(rows)} records with ft_decision 'unclear', dispositioned by PI decision 2026-12-24\n")
for disp in ("not_retrieved", "no_usable_data"):
    sel = [r for r in rows if r["disposition"] == disp]
    print(f"{disp}: {len(sel)}")
    for sg, n in Counter(r["subgroup"] for r in sel).most_common():
        ids = ", ".join(sorted(r["screen_id"] for r in sel if r["subgroup"] == sg))
        print(f"   {n:2d}  {sg}")
        print(f"       {ids}")
    print()
print(f"written: {dest.relative_to(ROOT)}")
