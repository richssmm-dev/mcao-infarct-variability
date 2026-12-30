"""27_pmc_html_to_text.py
Converts PMC article pages saved from the PI's browser (one JSON file: {screen_id: {pmc, html}}, the <main> element of
https://pmc.ncbi.nlm.nih.gov/articles/<PMCID>/) into plain text, for articles whose PMC record is not in the
E-utilities open subset (front matter only there). Tables become rows with " | " between cells, as in 18_*.py.
Input:  ~/Downloads/pmc_html_batch*.json (moved to data/raw/fulltext_pmc/ after use)
Output: data/raw/fulltext_pmc/<screen_id>_<PMCID>_html.txt and rows appended to data/processed/fulltext_pmc_manifest.csv
"""
import csv, glob, json, os, re, shutil
from html.parser import HTMLParser

SKIP = {"script", "style", "nav", "aside", "button", "svg", "noscript", "form"}
BLOCK = {"p", "div", "section", "h1", "h2", "h3", "h4", "h5", "li", "figcaption", "caption", "br", "tr", "table", "dt", "dd"}


class Txt(HTMLParser):
    def __init__(self):
        super().__init__(); self.out, self.skip, self.row = [], 0, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in SKIP or "similar" in (a.get("class") or "") or a.get("id") in ("similar-articles", "cited-by"): self.skip += 1; return
        if self.skip: return
        if tag == "tr": self.row = []
        elif tag in ("td", "th") and self.row is not None: self.row.append("")
        elif tag in ("h1", "h2", "h3", "h4"): self.out.append("\n## ")
        elif tag in BLOCK: self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1); return
        if self.skip: return
        if tag == "tr" and self.row is not None:
            self.out.append("\n" + " | ".join(c.strip() for c in self.row)); self.row = None

    def handle_data(self, data):
        if self.skip: return
        if self.row is not None and self.row: self.row[-1] += data
        else: self.out.append(data)


OUT = "data/raw/fulltext_pmc"; os.makedirs(OUT, exist_ok=True)
files = glob.glob(os.path.join(os.path.expanduser("~"), "Downloads", "pmc_html_batch*.json"))
man_path = "data/processed/fulltext_pmc_manifest.csv"
man = list(csv.DictReader(open(man_path, encoding="utf-8"))) if os.path.exists(man_path) else []
done = {m["screen_id"] for m in man if m["status"] == "ok"}
n_ok = n_bad = 0
for f in files:
    for sid, rec in json.load(open(f, encoding="utf-8")).items():
        if sid in done or "html" not in rec: continue
        p = Txt(); p.feed(rec["html"])
        txt = re.sub(r"[ \t]+", " ", "".join(p.out)); txt = re.sub(r"\n\s*\n+", "\n\n", txt).strip()
        ok = len(txt) >= 5000 and re.search(r"\b(methods|materials)\b", txt, re.I) is not None
        path = f"{OUT}/{sid}_{rec['pmc']}_html.txt"
        if ok:
            open(path, "w", encoding="utf-8").write(f"RECORD {sid} | {rec['pmc']} | source: PMC article page (HTML, saved in browser)\n\n{txt}\n\n=== END OF FULL TEXT ===\n")
            n_ok += 1
        else:
            n_bad += 1
        man = [m for m in man if m["screen_id"] != sid]
        man.append({"screen_id": sid, "route": "pmc_html", "path": path if ok else "", "status": "ok" if ok else "no_body_in_html"})
    shutil.move(f, os.path.join(OUT, os.path.basename(f)))
with open(man_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "route", "path", "status"]); w.writeheader(); w.writerows(man)
print(f"HTML pages converted: {n_ok} | without body: {n_bad} | files: {len(files)}")
