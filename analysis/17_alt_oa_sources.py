"""17_alt_oa_sources.py
Extra legal open-access routes for full texts still missing (route 'PI to obtain'):
  1. Europe PMC PDF render for records with a PMCID (author manuscripts / PMC articles outside the OA XML subset)
  2. OpenAlex locations (open API) - published/accepted versions with a PDF link
  3. Semantic Scholar openAccessPdf (open API)
No e-mail or credentials are sent. Files must start with %PDF; saved as data/raw/pdfs_oa/<screen_id>.pdf.
Output: data/processed/alt_oa_log.csv. Resumable (existing PDFs skipped).
"""
import csv, json, os, time, urllib.parse, urllib.request

OUT = "data/raw/pdfs_oa"; os.makedirs(OUT, exist_ok=True)
UA = "Mozilla/5.0 (compatible; mcao-variability-sr/1.0; academic open-access retrieval)"

def get(url, accept="*/*", timeout=60, limit=60 * 1024 * 1024):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(limit)

def try_pdf(url, dest):
    try:
        data = get(url, "application/pdf")
        if data[:4] == b"%PDF":
            open(dest, "wb").write(data); return True
    except Exception:
        pass
    return False

rows = [r for r in csv.DictReader(open("data/processed/fulltext_needed.csv", encoding="utf-8")) if r["fulltext_route"] == "PI to obtain"]
have = {f[:-4] for f in os.listdir(OUT) if f.endswith(".pdf")}
log = []
for r in rows:
    sid, doi, pmcid = r["screen_id"], (r["doi"] or "").strip(), (r["pmcid"] or "").strip()
    if sid in have:
        continue
    dest = os.path.join(OUT, sid + ".pdf"); route = ""
    if pmcid and pmcid != "NA":
        if try_pdf(f"https://europepmc.org/backend/ptpmcrender.fcgi?accid={pmcid}&blobtype=pdf", dest):
            route = "europepmc_render"
        time.sleep(0.5)
    if not route and doi and doi != "NA":
        try:
            w = json.loads(get("https://api.openalex.org/works/doi:" + urllib.parse.quote(doi), "application/json", 30))
            locs = [l for l in (w.get("locations") or []) if l.get("is_oa") and l.get("pdf_url")
                    and l.get("version") in ("publishedVersion", "acceptedVersion")]
            locs.sort(key=lambda l: (l.get("source") or {}).get("type") != "repository")
            for l in locs:
                if try_pdf(l["pdf_url"], dest):
                    route = "openalex"; break
                time.sleep(0.5)
        except Exception:
            pass
        time.sleep(0.2)
    if not route and doi and doi != "NA":
        try:
            s = json.loads(get("https://api.semanticscholar.org/graph/v1/paper/DOI:" + urllib.parse.quote(doi) + "?fields=openAccessPdf", "application/json", 30))
            u = (s.get("openAccessPdf") or {}).get("url")
            if u and try_pdf(u, dest):
                route = "semantic_scholar"
        except Exception:
            pass
        time.sleep(1.1)  # Semantic Scholar: ~1 request/s without key
    log.append({"screen_id": sid, "doi": doi, "pmcid": pmcid, "route": route or "not_found"})
    if len(log) % 100 == 0:
        print(len(log), "checked |", sum(1 for x in log if x["route"] != "not_found"), "new PDFs", flush=True)
with open("data/processed/alt_oa_log.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "doi", "pmcid", "route"]); w.writeheader(); w.writerows(log)
from collections import Counter
print("done:", Counter(x["route"] for x in log))
