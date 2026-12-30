"""16b_download_alt_locations.py
Second pass for OA PDFs: for records whose best Unpaywall location failed (403, landing page) or had no PDF link,
re-query Unpaywall for ALL oa_locations and try every PDF link of a published/accepted version (repositories first).
Same safety rules as 16_download_oa_pdfs.py. E-mail read from UNPAYWALL_EMAIL, never written to disk.
Output: appends to data/processed/oa_pdf_download_log.csv (pass = "alt").
"""
import csv, json, os, time, urllib.parse, urllib.request

email = os.environ["UNPAYWALL_EMAIL"]
OUT = "data/raw/pdfs_oa"
UA = "Mozilla/5.0 (compatible; mcao-variability-sr/1.0; academic open-access retrieval)"
up = list(csv.DictReader(open("data/processed/unpaywall_oa.csv", encoding="utf-8")))
have = {f[:-4] for f in os.listdir(OUT) if f.endswith(".pdf")}
todo = [r for r in up if r["is_oa"] == "True" and r["screen_id"] not in have and r["doi"]]
log = list(csv.DictReader(open("data/processed/oa_pdf_download_log.csv", encoding="utf-8")))
for k in log: k.setdefault("pass", "best")
got = 0
for r in todo:
    try:
        u = "https://api.unpaywall.org/v2/" + urllib.parse.quote(r["doi"]) + "?email=" + urllib.parse.quote(email)
        with urllib.request.urlopen(u, timeout=30) as resp:
            locs = json.load(resp).get("oa_locations") or []
    except Exception:
        continue
    locs = [l for l in locs if l.get("url_for_pdf") and l.get("version") in ("publishedVersion", "acceptedVersion")]
    locs.sort(key=lambda l: l.get("host_type") != "repository")
    status = "no_alt_pdf"
    for l in locs:
        try:
            req = urllib.request.Request(l["url_for_pdf"], headers={"User-Agent": UA, "Accept": "application/pdf"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read(60 * 1024 * 1024)
            if data[:4] == b"%PDF":
                open(os.path.join(OUT, r["screen_id"] + ".pdf"), "wb").write(data)
                status = "ok"; got += 1
                log.append({"screen_id": r["screen_id"], "doi": r["doi"], "version": l.get("version"), "host_type": l.get("host_type"),
                            "url": l["url_for_pdf"], "status": "ok", "bytes": len(data), "pass": "alt"})
                break
            status = "not_pdf"
        except Exception as e:
            status = f"error {getattr(e, 'code', type(e).__name__)}"
        time.sleep(1.0)
    if status != "ok":
        log.append({"screen_id": r["screen_id"], "doi": r["doi"], "version": "", "host_type": "", "url": "", "status": "alt_" + status, "bytes": 0, "pass": "alt"})
    time.sleep(0.2)
with open("data/processed/oa_pdf_download_log.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "doi", "version", "host_type", "url", "status", "bytes", "pass"]); w.writeheader(); w.writerows(log)
print(f"second pass: tried {len(todo)} records | new PDFs {got} | total PDFs now {len(have) + got}")
