"""18_prepare_fulltexts.py
Phase 4: download (Europe PMC fullTextXML) and convert to plain text the open-access full texts of the 2,000-record
sample (route 'Europe PMC XML' in data/processed/fulltext_needed.csv). Rendering identical to 02_fetch_oa_fulltext.py.
Outputs: data/raw/fulltext_oa/<screen_id>_<PMCID>.xml/.txt (git-ignored) and data/processed/fulltext_manifest.csv
(screen_id, route, path) covering Europe PMC texts and OA PDFs. Resumable.
"""
import csv, os, time, urllib.request, urllib.error, xml.etree.ElementTree as ET
OUT = "data/raw/fulltext_oa"; os.makedirs(OUT, exist_ok=True)

def text_of(el):
    return " ".join("".join(el.itertext()).split())

FLOATS = ("table-wrap", "fig")

def text_without_floats(el):
    parts = []
    def rec(e):
        if e.tag in FLOATS:
            if e.tail:
                parts.append(e.tail)
            return
        if e.text:
            parts.append(e.text)
        for c in e:
            rec(c)
        if e is not el and e.tail:
            parts.append(e.tail)
    rec(el)
    return " ".join("".join(parts).split())

def render(root):
    out = []
    front = root.find("front")
    if front is not None:
        t = front.find(".//article-title")
        if t is not None:
            out.append("TITLE: " + text_of(t))
        ab = front.find(".//abstract")
        if ab is not None:
            out.append("\n## ABSTRACT\n" + text_of(ab))
    body = root.find("body")

    def walk(el, depth):
        for ch in el:
            tag = ch.tag
            if tag == "sec":
                title = ch.find("title")
                if title is not None:
                    out.append("\n" + "#" * min(depth + 2, 5) + " " + text_of(title))
                walk(ch, depth + 1)
            elif tag == "p":
                # paragraphs may contain inline table-wrap / fig: render the paragraph text without
                # them, then each float as its own marked block
                floats = [c for c in ch.iter() if c.tag in ("table-wrap", "fig")]
                out.append(text_without_floats(ch))
                for f in floats:
                    render_float(f)
            elif tag in ("table-wrap", "fig"):
                render_float(ch)
            elif tag in ("list",):
                for it in ch.iter("list-item"):
                    out.append("- " + text_of(it))
            elif tag == "title":
                continue
            else:
                walk(ch, depth)

    def render_float(f):
        label = f.find("label")
        cap = f.find("caption")
        head = ("[TABLE " if f.tag == "table-wrap" else "[FIGURE ") + (text_of(label) if label is not None else "") + "]"
        out.append("\n" + head + " " + (text_of(cap) if cap is not None else ""))
        if f.tag == "table-wrap":
            for tr in f.iter("tr"):
                cells = [text_of(c) for c in tr if c.tag in ("td", "th")]
                out.append(" | ".join(cells))
            foot = f.find("table-wrap-foot")
            if foot is not None:
                out.append("Table footnote: " + text_of(foot))
        else:
            out.append("(Figure image not available in this text version; legend only.)")
        out.append("[END " + ("TABLE" if f.tag == "table-wrap" else "FIGURE") + "]\n")

    if body is not None:
        walk(body, 0)
    back = root.find("back")
    if back is not None:
        for sec in back.iter("sec"):
            title = sec.find("title")
            if title is not None and any(k in text_of(title).lower() for k in ("supplement", "funding", "conflict", "competing", "ethic", "data avail")):
                out.append("\n## " + text_of(title) + "\n" + text_of(sec))
        for fn in back.iter("fn-group"):
            out.append("\n## Footnotes\n" + text_of(fn))
    # floats placed in <floats-group> (common in some journals)
    fg = root.find("floats-group")
    if fg is not None:
        for f in fg:
            if f.tag in ("table-wrap", "fig"):
                render_float(f)
    return "\n".join(out)


man = []
rows = list(csv.DictReader(open("data/processed/fulltext_needed.csv", encoding="utf-8")))
for r in rows:
    sid = r["screen_id"]
    if r["fulltext_route"].startswith("PI PDF"):
        man.append({"screen_id": sid, "route": "pi_pdf", "path": f"data/raw/pdfs/{sid}.pdf", "status": "ok"}); continue
    if r["fulltext_route"].startswith("OA PDF"):
        man.append({"screen_id": sid, "route": "oa_pdf", "path": f"data/raw/pdfs_oa/{sid}.pdf", "status": "ok"}); continue
    if not r["fulltext_route"].startswith("Europe PMC"):
        continue
    pmcid = r["pmcid"]
    xml_path, txt_path = f"{OUT}/{sid}_{pmcid}.xml", f"{OUT}/{sid}_{pmcid}.txt"
    status = "ok"
    try:
        if not os.path.exists(xml_path):
            for attempt in range(6):
                try:
                    with urllib.request.urlopen(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML", timeout=60) as resp:
                        data = resp.read()
                    break
                except urllib.error.HTTPError as e:
                    if e.code in (404, 500): raise RuntimeError(f"not_available_http_{e.code}")
                    time.sleep(3 * (attempt + 1))
                except Exception:  # DNS failures, timeouts, dropped connections: retry with backoff
                    if attempt == 5: raise
                    time.sleep(10 * (attempt + 1))
            open(xml_path, "wb").write(data); time.sleep(0.4)
        root = ET.parse(xml_path).getroot()
        txt = render(root)
        header = f"RECORD {sid} | {pmcid} | source: Europe PMC fullTextXML"
        open(txt_path, "w", encoding="utf-8").write(header + "\n\n" + txt + "\n\n=== END OF FULL TEXT ===\n")
        if root.find("body") is None or len(txt) < 5000: status = "abstract_or_partial_only"
    except Exception as e:
        status = str(e)
    man.append({"screen_id": sid, "route": "epmc_xml", "path": txt_path, "status": status})
with open("data/processed/fulltext_manifest.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "route", "path", "status"]); w.writeheader(); w.writerows(man)
from collections import Counter
print(Counter((m["route"], m["status"].split(":")[0]) for m in man))
