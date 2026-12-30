#!/usr/bin/env python3
"""74_duplicate_review.py  (phase 6, for the PI's decision)

60_qc_phase5.R flags "possible duplicate publications" and tells the reader to see
possible_duplicates_for_review.csv - a file it never writes. This builds it, and on better evidence than the
author-year-group-count key the check uses, which on its own catches a lot of coincidence: two 2015 papers by
the same prolific author with three groups each are usually two papers.

The strong evidence for a duplicate publication is not bibliographic, it is the data. If two records report
control groups with the same mean, the same dispersion and the same n, they are reporting the same animals.
Each candidate pair is therefore scored on three independent signals, and the pairs are ordered so the PI
reads the decided cases first:

  identical control data   the same (mean, dispersion, n) triple appears in both records
  title similarity         token overlap of the two titles, where titles are available
  bibliographic match      same DOI, or same first author + year + journal

A pair whose control data match exactly needs no judgement. A pair sharing only author and year needs the
titles read, which is why they are in the file.

Writes:
  data/processed/analysis/possible_duplicates_for_review.csv   one row per pair, with an empty `decision`
                                                               column for the PI to fill in
  reports/06_duplicates_for_review.md                          the same pairs laid out to read
Run: python analysis/74_duplicate_review.py
"""
import csv, re, sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E, A, R = ROOT / "data/processed/extraction", ROOT / "data/processed/analysis", ROOT / "reports"

def read(p):
    with open(p, encoding="utf-8-sig", errors="replace") as fh:
        return list(csv.DictReader(fh))

arts = {r["screen_id"]: r for r in read(E / "final_articles.csv") if r.get("ft_decision") == "include"}

# Pairs the PI has already ruled on are carried through marked, not re-asked.
decided = {}
dp = E / "duplicate_decisions.csv"
if dp.exists():
    for r in read(dp):
        decided[frozenset((r["removed_study_id"], r["kept_study_id"]))] = r

# Titles live in the screening tables, not in final_articles.csv.
titles = {}
for name in ("fulltext_needed.csv", "fulltext_two_phase.csv", "missing_doi_lookup.csv"):
    p = ROOT / "data/processed" / name
    if not p.exists(): continue
    for r in read(p):
        sid, t = r.get("screen_id"), (r.get("title") or "").strip()
        if sid and t and sid not in titles: titles[sid] = t

# Control-group values, the decisive signal.
groups = defaultdict(list)
for r in read(E / "final_groups.csv"):
    sid = r.get("study_id")
    if sid not in arts: continue
    def num(k):
        v = (r.get(k) or "").strip()
        m = re.match(r"^-?\d*\.?\d+", v)
        return float(m.group(0)) if m else None
    trip = (num("infarct_mean"), num("dispersion_value"), num("n_analyzed"))
    # The dispersion has to be present for a match to mean anything. Without it the "triple" collapses to
    # (mean, n), and pairs like (45, n=6) or (32, n=6) are commonplace - three pairs were ranked "probable"
    # on exactly that coincidence before this condition was added.
    if None not in trip:
        groups[sid].append(trip)

STOP = set("the a an of in on for and with to by its their effects effect study rats mice rat mouse "
           "cerebral ischemia ischemic brain injury after following induced model via".split())
def toks(t):
    return {w for w in re.findall(r"[a-z]{3,}", (t or "").lower()) if w not in STOP}
def jaccard(a, b):
    A_, B_ = toks(a), toks(b)
    return len(A_ & B_) / len(A_ | B_) if A_ and B_ else 0.0

def norm_doi(d):
    d = (d or "").strip().lower()
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d)

# Candidate pairs: anything sharing a DOI, an author-year, or an identical control triple.
cand = set()
by_doi, by_ay, by_trip = defaultdict(list), defaultdict(list), defaultdict(list)
for sid, r in arts.items():
    d = norm_doi(r.get("study_doi"))
    if d: by_doi[d].append(sid)
    au = (r.get("study_first_author") or "").strip().lower()
    yr = (r.get("study_year") or "").strip()
    if au and yr: by_ay[(au, yr)].append(sid)
    for t in groups.get(sid, []): by_trip[t].append(sid)
for bucket in list(by_doi.values()) + list(by_ay.values()) + list(by_trip.values()):
    for a, b in combinations(sorted(set(bucket)), 2): cand.add((a, b))

rows = []
for a, b in sorted(cand):
    ra, rb = arts[a], arts[b]
    shared = set(groups.get(a, [])) & set(groups.get(b, []))
    sim = jaccard(titles.get(a), titles.get(b))
    same_doi = bool(norm_doi(ra.get("study_doi"))) and norm_doi(ra.get("study_doi")) == norm_doi(rb.get("study_doi"))
    same_ayj = ((ra.get("study_first_author") or "").lower() == (rb.get("study_first_author") or "").lower()
                and ra.get("study_year") == rb.get("study_year")
                and (ra.get("study_journal") or "").lower() == (rb.get("study_journal") or "").lower())
    # Evidence tier, strongest first. Only the top tier is self-evident.
    if same_doi or len(shared) >= 2:
        tier, why = "1 certain", ("same DOI" if same_doi else f"{len(shared)} identical control groups")
    elif (len(shared) == 1 and sim >= 0.3) or (sim >= 0.6 and same_ayj):
        tier, why = "2 probable", (f"one identical control group (mean, dispersion and n) plus title overlap {sim:.2f}"
                                   if shared else f"near-identical title ({sim:.2f}) in the same journal and year")
    elif len(shared) == 1:
        tier, why = "3 to read", "one identical (mean, dispersion, n) but unrelated titles - likely coincidence"
    elif sim >= 0.45 or same_ayj:
        tier, why = "3 to read", (f"title overlap {sim:.2f}" if sim >= 0.45 else "same author, year and journal")
    else:
        tier, why = "4 weak", f"shares the author-year key only (title overlap {sim:.2f})"
    dec = decided.get(frozenset((a, b)))
    if dec:
        tier = "0 decided"
        why = f"already decided {dec['decided_on']}: duplicate, kept {dec['kept_study_id']}"
    rows.append(dict(
        tier=tier, evidence=why, decision=("duplicate" if dec else ""), id_a=a, id_b=b,
        author=ra.get("study_first_author", ""), year_a=ra.get("study_year", ""), year_b=rb.get("study_year", ""),
        journal_a=ra.get("study_journal", ""), journal_b=rb.get("study_journal", ""),
        doi_a=ra.get("study_doi", ""), doi_b=rb.get("study_doi", ""),
        title_a=titles.get(a, ""), title_b=titles.get(b, ""),
        n_groups_a=ra.get("n_groups", ""), n_groups_b=rb.get("n_groups", ""),
        identical_control_groups=len(shared), title_similarity=round(sim, 3),
        shared_values="; ".join(f"mean {m:g}, disp {d if d is None else format(d,'g')}, n {int(n)}"
                                for m, d, n in sorted(shared)[:4])))

rows.sort(key=lambda r: (r["tier"], -r["identical_control_groups"], -r["title_similarity"]))
cols = ["tier", "evidence", "decision", "id_a", "id_b", "author", "year_a", "year_b", "journal_a", "journal_b",
        "doi_a", "doi_b", "title_a", "title_b", "n_groups_a", "n_groups_b",
        "identical_control_groups", "title_similarity", "shared_values"]
dest = A / "possible_duplicates_for_review.csv"
with open(dest, "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)

tiers = defaultdict(int)
for r in rows: tiers[r["tier"]] += 1
print(f"{len(rows)} candidate pairs across {len(arts)} included studies")
for t in sorted(tiers): print(f"  {t}: {tiers[t]}")

# A version to read rather than to filter.
with open(R / "06_duplicates_for_review.md", "w", encoding="utf-8") as fh:
    fh.write("# Possíveis publicações duplicadas, para decisão do PI\n\n")
    fh.write(f"{len(rows)} pares candidatos entre os {len(arts)} estudos incluídos. "
             "Gerado por `analysis/74_duplicate_review.py`.\n\n")
    fh.write("A evidência forte não é bibliográfica, é o dado: se dois registros trazem grupos controle com a "
             "mesma média, a mesma dispersão e o mesmo n, estão relatando os mesmos animais. Os pares estão "
             "ordenados por força de evidência, então os decididos vêm primeiro.\n\n")
    fh.write("Marque a decisão na coluna `decision` de "
             "`data/processed/analysis/possible_duplicates_for_review.csv`: `duplicate` (manter só um) ou "
             "`not_duplicate`. Para um par duplicado, diga também qual registro fica.\n\n")
    cur = None
    for r in rows:
        if r["tier"] != cur:
            cur = r["tier"]
            labels = {"1 certain": "Tier 1 — certos (não precisam de julgamento)",
                      "2 probable": "Tier 2 — prováveis",
                      "3 to read": "Tier 3 — precisam que você leia os títulos",
                      "4 weak": "Tier 4 — evidência fraca, provavelmente coincidência"}
            fh.write(f"\n## {labels.get(cur, cur)}\n\n")
        fh.write(f"**{r['id_a']} vs {r['id_b']}** — {r['evidence']}\n\n")
        fh.write(f"- {r['author']} {r['year_a']}, *{r['journal_a']}*  \n  {r['title_a'] or '(título não disponível)'}  \n")
        if r["doi_a"]: fh.write(f"  DOI: {r['doi_a']}\n")
        fh.write(f"- {r['author']} {r['year_b']}, *{r['journal_b']}*  \n  {r['title_b'] or '(título não disponível)'}  \n")
        if r["doi_b"]: fh.write(f"  DOI: {r['doi_b']}\n")
        if r["identical_control_groups"]:
            fh.write(f"- **{r['identical_control_groups']} grupo(s) controle idêntico(s)**: {r['shared_values']}\n")
        fh.write(f"- grupos: {r['n_groups_a']} e {r['n_groups_b']} | semelhança de título: {r['title_similarity']}\n\n")
print(f"written: {dest.relative_to(ROOT)}")
print(f"         reports/06_duplicates_for_review.md")
