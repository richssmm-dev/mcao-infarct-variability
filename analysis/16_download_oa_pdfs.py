"""16_download_oa_pdfs.py
Phase 4 prep: download open-access PDFs found by Unpaywall (published or accepted versions only; submitted
versions/preprints are skipped). Downloaded files are untrusted data: saved as <screen_id>.pdf in
data/raw/pdfs_oa/ (git-ignored), only accepted if the content starts with %PDF, never executed.
Input : data/processed/unpaywall_oa.csv   Output: data/processed/oa_pdf_download_log.csv
Run   : python -I analysis/16_download_oa_pdfs.py   (resumable: existing PDFs are skipped)
"""
import csv, os, time, urllib.request

OUT = "data/raw/pdfs_oa"; os.makedirs(OUT, exist_ok=True)
UA = "Mozilla/5.0 (compatible; mcao-variability-sr/1.0; academic open-access retrieval)"
rows = [r for r in csv.DictReader(open("data/processed/unpaywall_oa.csv", encoding="utf-8"))
        if r["is_oa"] == "True" and r["pdf_url"] and r["version"] in ("publishedVersion", "acceptedVersion")]
log = []
for r in rows:
    dest = os.path.join(OUT, r["screen_id"] + ".pdf")
    entry = {"screen_id": r["screen_id"], "doi": r["doi"], "version": r["version"], "host_type": r["host_type"],
             "url": r["pdf_url"], "status": "", "bytes": 0}
    if os.path.exists(dest) and os.path.getsize(dest) > 10000:
        entry.update(status="ok_cached", bytes=os.path.getsize(dest)); log.append(entry); continue
    try:
        req = urllib.request.Request(r["pdf_url"], headers={"User-Agent": UA, "Accept": "application/pdf"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read(60 * 1024 * 1024)
        if data[:4] == b"%PDF":
            open(dest, "wb").write(data); entry.update(status="ok", bytes=len(data))
        else:
            entry["status"] = "not_pdf (landing page or block)"
    except Exception as e:
        entry["status"] = f"error: {type(e).__name__} {getattr(e, 'code', '')}".strip()
    log.append(entry)
    time.sleep(1.0)
with open("data/processed/oa_pdf_download_log.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(log[0])); w.writeheader(); w.writerows(log)
ok = [x for x in log if x["status"].startswith("ok")]
print(f"attempted {len(log)} | PDFs saved {len(ok)} | MB {sum(int(x['bytes']) for x in ok) / 1e6:.0f} | failed {len(log) - len(ok)}")
