# -*- coding: utf-8 -*-
"""Relative recall of the PubMed strategy against an independently sourced gold standard.

The protocol commits to testing the search against studies known to be eligible. Picking those
from our own sample would be circular, and picking them from model-organised reviews would be
circular in a subtler way, since such reviews find exactly the studies that name the model the
way our string does. The gold standard therefore comes from the reference lists of preclinical
meta-analyses organised by INTERVENTION: those authors found their studies by drug name, so how
each study words the model is independent of the search that retrieved it.

Eligibility is screened on the content of the abstract, never on the presence of the terms the
string looks for, which would assume what the test is meant to measure.

Writes data/processed/analysis/search_recall_gold_standard.csv. Run: python -I analysis/111_search_recall.py
"""
import csv, io, json, os, re, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "processed", "analysis", "search_recall_gold_standard.csv")
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/MED/%s/references?format=json&pageSize=1000"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

# Preclinical stroke meta-analyses organised by intervention, not by model.
REVIEWS = {"37802493": "resveratrol", "39985090": "berberine", "33210575": "uric acid",
           "39017715": "hydrogen sulfide", "38552935": "apelin", "39182717": "nitroglycerin",
           "31165092": "fever", "30489210": "rapamycin"}

BLOCK1 = ('"middle cerebral artery occlusion"[tiab] OR MCAO[tiab] OR tMCAO[tiab] OR pMCAO[tiab] '
          'OR "focal cerebral ischemia"[tiab] OR "focal cerebral ischaemia"[tiab] '
          'OR "intraluminal filament"[tiab] OR "intraluminal suture"[tiab]')
REST = ('AND (rat[tiab] OR rats[tiab] OR mouse[tiab] OR mice[tiab] OR rodent*[tiab] '
        'OR Rats[mh] OR Mice[mh] OR Rodentia[mh]) '
        'NOT (review[pt] OR "systematic review"[pt] OR meta-analysis[pt] OR comment[pt] '
        'OR editorial[pt]) AND 2000:2025[dp]')
# Listed in protocol/search_strategies.md as candidates to test before freezing the strategy.
CANDIDATE_TERMS = (' OR "MCA occlusion"[tiab]'
                   ' OR "embolic stroke"[tiab] OR "focal embolic"[tiab] OR "embolic model"[tiab]'
                   ' OR "Infarction, Middle Cerebral Artery"[mh]'
                   ' OR "middle cerebral artery"[tiab]')

MODEL = re.compile(r'middle cerebral artery|MCAO|tMCAO|pMCAO|focal (cerebral |brain )?isch[ae]mi|'
                   r'intraluminal (filament|suture)|MCA occlusion|embolic stroke model|'
                   r'cerebral isch[ae]mia[- ]reperfusion|transient focal', re.I)
RODENT = re.compile(r'\brats?\b|\bmice\b|\bmouse\b|rodent|sprague|wistar|C57BL|BALB', re.I)
OUTCOME = re.compile(r'infarct (volume|size|area|vol)|lesion volume|TTC|triphenyltetrazolium|'
                     r'cerebral infarction (volume|size)', re.I)
EXCLUDE = re.compile(r'\bhuman\b|\bpatients?\b|clinical trial|global isch|photothrombo|'
                     r'endothelin-1|neonatal hypoxi|hypoxic-isch', re.I)
BAD_PT = {"Review", "Systematic Review", "Meta-Analysis", "Comment", "Editorial", "Letter"}


def get(url, data=None):
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read().decode("utf-8", "replace")


def pool_references():
    pool = {}
    for pmid, drug in REVIEWS.items():
        d = json.loads(get(EPMC % pmid))
        for r in d.get("referenceList", {}).get("reference", []):
            pid, yr = r.get("id"), r.get("pubYear")
            if not pid or r.get("source") != "MED" or not yr or not 2000 <= int(yr) <= 2025:
                continue
            pool.setdefault(pid, {"year": int(yr), "j": r.get("journalAbbreviation", ""),
                                  "title": r.get("title", ""), "from": set()})["from"].add(drug)
        time.sleep(0.4)
    return pool


def fetch_records(ids):
    recs = {}
    for i in range(0, len(ids), 150):
        q = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(ids[i:i + 150]),
                                    "rettype": "abstract", "retmode": "xml"})
        raw = get(EUTILS + "efetch.fcgi?" + q)
        for a in re.findall(r"<PubmedArticle>.*?</PubmedArticle>", raw, re.S):
            m = re.search(r"<PMID[^>]*>(\d+)</PMID>", a)
            if not m:
                continue
            strip = lambda x: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x)).strip()
            t = re.search(r"<ArticleTitle[^>]*>(.*?)</ArticleTitle>", a, re.S)
            recs[m.group(1)] = {
                "ti": strip(t.group(1)) if t else "",
                "ab": " ".join(strip(x) for x in
                               re.findall(r"<AbstractText[^>]*>(.*?)</AbstractText>", a, re.S)),
                "pt": {strip(x) for x in
                       re.findall(r"<PublicationType[^>]*>(.*?)</PublicationType>", a, re.S)}}
        time.sleep(0.5)
    return recs


def eligible(rec):
    blob = rec["ti"] + " " + rec["ab"]
    return (rec["ab"] and not (BAD_PT & rec["pt"]) and not EXCLUDE.search(rec["ti"])
            and MODEL.search(blob) and RODENT.search(blob) and OUTCOME.search(blob))


def retrieved(ids, extra=""):
    term = "((%s%s) %s) AND (%s)" % (BLOCK1, extra, REST,
                                     " OR ".join("%s[uid]" % p for p in ids))
    body = urllib.parse.urlencode({"db": "pubmed", "term": term,
                                   "retmax": "500", "retmode": "json"}).encode()
    return set(json.loads(get(EUTILS + "esearch.fcgi", body))["esearchresult"]["idlist"])


def main():
    pool = pool_references()
    recs = fetch_records(sorted(pool))
    gold = [p for p in sorted(pool) if p in recs and eligible(recs[p])]
    if not gold:
        sys.exit("no eligible studies found; the sourcing step failed")
    now, aug = retrieved(gold), retrieved(gold, CANDIDATE_TERMS)
    with io.open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["pmid", "year", "journal", "title", "sourced_from_reviews",
                    "retrieved_by_current_string", "retrieved_with_candidate_terms"])
        for p in gold:
            w.writerow([p, pool[p]["year"], pool[p]["j"], recs[p]["ti"],
                        ";".join(sorted(pool[p]["from"])), int(p in now), int(p in aug)])
    print("gold standard: %d studies from %d intervention-led reviews" % (len(gold), len(REVIEWS)))
    print("  current string:        %d/%d (%.1f%%)" % (len(now), len(gold), 100 * len(now) / len(gold)))
    print("  with candidate terms:  %d/%d (%.1f%%)" % (len(aug), len(gold), 100 * len(aug) / len(gold)))
    print("  protocol target is 95%%; written to %s" % os.path.normpath(OUT))


if __name__ == "__main__":
    main()
