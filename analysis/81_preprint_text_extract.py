"""Turn each retrieved preprint into plain text and flag where the infarct
numbers live.

Two outputs:
  data/processed/sr_preprints/text/<screen_id>.txt   the extracted text
  data/processed/sr_preprints/text_index.csv         one row per preprint

The index carries the page and character counts, whether the text looks like a
real manuscript body rather than a cover page, and a count of the cues that say
a control-group infarct value is reported numerically (mean +/- dispersion near
an infarct word). Those counts only route the reading; no value is taken from
them.
"""
import csv, os, re, sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "data", "processed", "sr_preprints", "fulltext_manifest.csv")
TEXTDIR = os.path.join(ROOT, "data", "processed", "sr_preprints", "text")
INDEX = os.path.join(ROOT, "data", "processed", "sr_preprints", "text_index.csv")

INFARCT = re.compile(r"infarct|infarction|lesion volume|ischemi[ac] (?:core|volume)", re.I)
PM = re.compile(r"(\d+(?:\.\d+)?)\s*(?:\u00b1|\+/-|\+-)\s*(\d+(?:\.\d+)?)")
NSIZE = re.compile(r"\bn\s*=\s*(\d+)", re.I)
SEMWORD = re.compile(r"\bS\.?E\.?M\.?\b|standard error", re.I)
SDWORD = re.compile(r"\bS\.?D\.?\b|standard deviation", re.I)
SECTIONS = ("method", "result", "discussion")


def pdf_text(path):
    import pymupdf
    doc = pymupdf.open(path)
    try:
        return len(doc), "\n".join(p.get_text() for p in doc)
    finally:
        doc.close()


def xml_text(path):
    root = ET.parse(path).getroot()
    return 0, "\n".join(t.strip() for t in root.itertext() if t and t.strip())


def main():
    os.makedirs(TEXTDIR, exist_ok=True)
    rows = [r for r in csv.DictReader(open(MANIFEST, encoding="utf-8"))
            if r["status"] == "200" and r["path"]]
    out = []
    for r in rows:
        sid, path = r["screen_id"], os.path.join(ROOT, r["path"])
        rec = {"screen_id": sid, "server": r["server"], "pages": "", "chars": "",
               "has_body": "", "pm_near_infarct": "", "n_equals": "",
               "sem_words": "", "sd_words": "", "error": ""}
        try:
            if path.lower().endswith(".pdf"):
                pages, txt = pdf_text(path)
            else:
                pages, txt = xml_text(path)
            txt = re.sub(r"[ \t]+", " ", txt)
            with open(os.path.join(TEXTDIR, sid + ".txt"), "w", encoding="utf-8") as fh:
                fh.write(txt)
            low = txt.lower()
            near = 0
            for m in PM.finditer(txt):
                a, b = max(0, m.start() - 220), min(len(txt), m.end() + 220)
                if INFARCT.search(txt[a:b]):
                    near += 1
            rec.update({
                "pages": str(pages), "chars": str(len(txt)),
                "has_body": "Y" if sum(s in low for s in SECTIONS) >= 2
                            and len(txt) > 8000 else "N",
                "pm_near_infarct": str(near),
                "n_equals": str(len(NSIZE.findall(txt))),
                "sem_words": str(len(SEMWORD.findall(txt))),
                "sd_words": str(len(SDWORD.findall(txt))),
            })
        except Exception as exc:  # noqa: BLE001 - recorded in the index
            rec["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:160])
        out.append(rec)
    with open(INDEX, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]) if out else
                           ["screen_id"]); w.writeheader(); w.writerows(out)
    ok = [r for r in out if not r["error"]]
    body = [r for r in ok if r["has_body"] == "Y"]
    withnum = [r for r in body if int(r["pm_near_infarct"]) > 0]
    print("%d texts, %d with a manuscript body, %d reporting mean +/- dispersion "
          "next to an infarct word" % (len(ok), len(body), len(withnum)))
    if len(ok) != len(out):
        print("failed: %s" % [r["screen_id"] for r in out if r["error"]])


if __name__ == "__main__":
    sys.exit(main())
