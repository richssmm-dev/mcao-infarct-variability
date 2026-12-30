"""Probe Europe PMC for full-text availability of the advancing preprints.

Writes data/processed/sr_preprints/retrieval_probe.csv. Read-only: no PDFs are
downloaded here, only the Europe PMC search record for each DOI.
"""
import csv, glob, json, os, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "processed", "preprints_set_aside.csv")
DEC = os.path.join(ROOT, "data", "processed", "sr_preprints", "decisions")
OUT = os.path.join(ROOT, "data", "processed", "sr_preprints", "retrieval_probe.csv")
API = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
UA = "systematic-review-bot/1.0 (open API client)"


def epmc(doi):
    q = urllib.parse.urlencode({
        "query": 'DOI:"%s"' % doi, "format": "json", "resultType": "core",
        "pageSize": "5",
    })
    req = urllib.request.Request(API + "?" + q, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as fh:
        return json.loads(fh.read().decode("utf-8"))


def main():
    rows = {r["screen_id"]: r for r in csv.DictReader(open(SRC, encoding="utf-8"))}
    dec = {}
    for f in sorted(glob.glob(os.path.join(DEC, "*.json"))):
        for x in json.load(open(f, encoding="utf-8"))["decisions"]:
            dec[x["id"]] = x
    adv = [k for k in sorted(rows) if dec.get(k, {}).get("d") in ("include", "unclear")]

    done = {}
    if os.path.exists(OUT):
        done = {r["screen_id"]: r for r in csv.DictReader(open(OUT, encoding="utf-8"))}

    fields = ["screen_id", "doi", "server", "epmc_id", "source", "is_open_access",
              "in_epmc", "has_pdf", "has_fulltext_xml", "has_suppl", "published_doi", "error"]
    out = []
    for i, sid in enumerate(adv, 1):
        if sid in done:
            out.append(done[sid]); continue
        r = rows[sid]
        rec = {"screen_id": sid, "doi": r["doi"], "server": r["journal"],
               "epmc_id": "", "source": "", "is_open_access": "", "in_epmc": "",
               "has_pdf": "", "has_fulltext_xml": "", "has_suppl": "",
               "published_doi": "", "error": ""}
        try:
            js = epmc(r["doi"])
            hits = js.get("resultList", {}).get("result", [])
            if not hits:
                rec["error"] = "not_in_epmc"
            else:
                h = hits[0]
                tl = h.get("fullTextIdList", {}).get("fullTextId", [])
                rec.update({
                    "epmc_id": h.get("id", ""), "source": h.get("source", ""),
                    "is_open_access": h.get("isOpenAccess", ""),
                    "in_epmc": h.get("inEPMC", ""),
                    "has_pdf": h.get("hasPDF", ""),
                    "has_fulltext_xml": "Y" if tl else "N",
                    "has_suppl": h.get("hasSuppl", ""),
                    "published_doi": (h.get("commentCorrectionList", {}) or {}) and "",
                })
        except Exception as exc:  # noqa: BLE001 - recorded, not swallowed
            rec["error"] = "%s: %s" % (type(exc).__name__, exc)
        out.append(rec)
        with open(OUT, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(out)
        if i % 25 == 0:
            print("  %d/%d" % (i, len(adv)), flush=True)
        time.sleep(0.25)
    print("wrote %s (%d rows)" % (OUT, len(out)))


if __name__ == "__main__":
    sys.exit(main())
