"""21_two_phase_fulltext_sample.py
Two-phase sampling of full texts that need PI retrieval (protocol amendment, PI 2026-11-26).
Stratum A: title/abstract mentions infarct/lesion volume or size, TTC or triphenyltetrazolium -> all retrieved.
Stratum B: no such mention -> simple random sample of 150 (seed 20261126); sampling weight = N_B / 150.
Records with a full text already available (Europe PMC XML, OA PDF, Zotero PDF) keep weight 1 within their stratum
assignment, because they were not subsampled. Strata are assigned for ALL 1,869 advanced records.
Outputs: data/processed/fulltext_two_phase.csv (screen_id, stratum, selected, weight, route),
         data/processed/dois_A_prioridade.txt, data/processed/dois_B_sorteio.txt, data/processed/no_doi_AB.csv
"""
import csv, random, re

RX = re.compile(r"infarct(ion)? (volume|size|area|ratio|rate)|lesion (volume|size)|\bTTC\b|triphenyltetrazolium", re.I)
N_B_SAMPLE, SEED = 150, 20261126
sample = {r["sample_id"]: r for r in csv.DictReader(open("data/processed/sample_2000.csv", encoding="utf-8"))}
need = list(csv.DictReader(open("data/processed/fulltext_needed.csv", encoding="utf-8")))
rows = []
for r in need:
    s = sample[r["sample_id"]]
    txt = (s["title"] or "") + " " + (s["abstract"] if s["abstract"] != "NA" else "")
    rows.append({"screen_id": r["screen_id"], "doi": r["doi"], "pmid": r["pmid"], "year": r["year"], "title": r["title"],
                 "stratum": "A" if RX.search(txt) else "B", "route": r["fulltext_route"]})
pi_B = sorted(x["screen_id"] for x in rows if x["stratum"] == "B" and x["route"] == "PI to obtain")
random.seed(SEED)
chosen_B = set(random.sample(pi_B, min(N_B_SAMPLE, len(pi_B))))
w_B = len(pi_B) / len(chosen_B)
for x in rows:
    pending = x["route"] == "PI to obtain"
    x["selected"] = (not pending) or x["stratum"] == "A" or x["screen_id"] in chosen_B
    x["weight"] = round(w_B, 4) if (pending and x["stratum"] == "B" and x["selected"]) else (1.0 if x["selected"] else 0.0)
with open("data/processed/fulltext_two_phase.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "stratum", "selected", "weight", "route", "doi", "pmid", "year", "title"])
    w.writeheader(); w.writerows(rows)

def write_list(path, items, label):
    wd = [x for x in items if x["doi"] and x["doi"] != "NA"]
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {label}: {len(wd)} com DOI - salvar o PDF com o nome indicado em data/raw/pdfs/\n")
        for x in sorted(wd, key=lambda x: x["screen_id"]):
            f.write(f"{x['screen_id']}.pdf\thttps://doi.org/{x['doi']}\n")
    return [x for x in items if x not in wd]

todo = [x for x in rows if x["route"] == "PI to obtain" and x["selected"]]
nd = write_list("data/processed/dois_A_prioridade.txt", [x for x in todo if x["stratum"] == "A"], "Grupo A (prioridade)")
nd += write_list("data/processed/dois_B_sorteio.txt", [x for x in todo if x["stratum"] == "B"], "Grupo B (sorteio de 150)")
with open("data/processed/no_doi_AB.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh); w.writerow(["save_as", "stratum", "pmid", "year", "title"])
    for x in sorted(nd, key=lambda x: x["screen_id"]): w.writerow([x["screen_id"] + ".pdf", x["stratum"], x["pmid"], x["year"], x["title"]])
from collections import Counter
print("strata (all advanced):", Counter(x["stratum"] for x in rows))
print("to obtain: A", sum(1 for x in todo if x["stratum"] == "A"), "| B", sum(1 for x in todo if x["stratum"] == "B"),
      f"(of {len(pi_B)}, weight {w_B:.2f}) | without DOI", len(nd))
