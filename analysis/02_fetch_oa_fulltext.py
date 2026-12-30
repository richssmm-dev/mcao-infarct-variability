"""02_fetch_oa_fulltext.py
Pilot full-text stage: download open-access full texts (JATS XML) from the Europe PMC REST API
for the records advanced at title/abstract, and convert them to plain text that keeps section
headings, tables (one row per line, cells separated by " | ") and figure/table legends.

Inputs : data/processed/sr_pilot/decisions.json, records.json, data/processed/pilot_sample.csv
Outputs: data/raw/fulltext_oa/<Rxxxxx>_PMCxxxx.xml and .txt  (excluded from version control)
         data/processed/sr_pilot/ft_map.csv  (id,pdf  -> used by prepare_fulltext.py --map)
         data/processed/sr_pilot/ft_retrieval_log.csv
Run: python -I analysis/02_fetch_oa_fulltext.py   (from the project root)
"""
import csv, json, os, sys, time, urllib.request, urllib.error, xml.etree.ElementTree as ET

ROOT = os.getcwd()
WORK = os.path.join(ROOT, "data", "processed", "sr_pilot")
OUT = os.path.join(ROOT, "data", "raw", "fulltext_oa")
os.makedirs(OUT, exist_ok=True)

dec = json.load(open(os.path.join(WORK, "decisions.json"), encoding="utf-8"))
recs = {u["id"]: u for u in json.load(open(os.path.join(WORK, "records.json"), encoding="utf-8"))["unique"]}
sample = {r["pmid"]: r for r in csv.DictReader(open(os.path.join(ROOT, "data", "processed", "pilot_sample.csv"), encoding="utf-8"))}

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

log, mp = [], []
for rid in sorted(dec):
    if dec[rid]["final"]["d"] not in ("include", "unclear"):
        continue
    pmid = recs[rid]["pmid"]
    s = sample.get(pmid, {})
    pmcid = s.get("epmc_pmcid") or s.get("pmcid") or ""
    if pmcid in ("", "NA") or s.get("epmc_has_fulltext_xml") != "Y":
        log.append({"id": rid, "pmid": pmid, "pmcid": pmcid, "status": "no_open_fulltext", "chars": 0})
        continue
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
    xml_path = os.path.join(OUT, f"{rid}_{pmcid}.xml")
    txt_path = os.path.join(OUT, f"{rid}_{pmcid}.txt")
    try:
        if not os.path.exists(xml_path):
            data = None
            for attempt in range(4):
                try:
                    with urllib.request.urlopen(url, timeout=60) as r:
                        data = r.read()
                    break
                except urllib.error.HTTPError as e:
                    # Europe PMC answers 404/500 when the article is in Europe PMC but not in the
                    # open-access subset: the full text is not available through the API.
                    if e.code in (404, 500):
                        raise RuntimeError(f"not_in_OA_subset (HTTP {e.code})")
                    if attempt == 3:
                        raise
                    time.sleep(3 * (attempt + 1))
                except Exception:
                    if attempt == 3:
                        raise
                    time.sleep(3 * (attempt + 1))
            open(xml_path, "wb").write(data)
            time.sleep(0.5)
        root = ET.parse(xml_path).getroot()
        txt = render(root)
        has_body = root.find("body") is not None
        open(txt_path, "w", encoding="utf-8").write(f"RECORD {rid} | PMID {pmid} | {pmcid} | source: Europe PMC fullTextXML\n\n" + txt + "\n\n=== END OF FULL TEXT ===\n")
        status = "ok" if has_body and len(txt) > 5000 else "abstract_or_partial_only"
        log.append({"id": rid, "pmid": pmid, "pmcid": pmcid, "status": status, "chars": len(txt)})
        if status == "ok":
            mp.append({"id": rid, "pdf": txt_path.replace("\\", "/")})
    except Exception as e:  # recorded, never silently dropped
        st = str(e) if str(e).startswith("not_in_OA_subset") else f"error: {e}"
        log.append({"id": rid, "pmid": pmid, "pmcid": pmcid, "status": st, "chars": 0})

with open(os.path.join(WORK, "ft_map.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["id", "pdf"]); w.writeheader(); w.writerows(mp)
with open(os.path.join(WORK, "ft_retrieval_log.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["id", "pmid", "pmcid", "status", "chars"]); w.writeheader(); w.writerows(log)
from collections import Counter
print(Counter(r["status"].split(":")[0] for r in log))
