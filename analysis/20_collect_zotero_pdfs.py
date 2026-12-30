"""20_collect_zotero_pdfs.py
Copy PDFs that the PI's Zotero found for the full-text list into data/raw/pdfs/<screen_id>.pdf.
Reads a COPY of zotero.sqlite (Zotero locks the original while open); the screen ID is in each item's Call Number.
Only files starting with %PDF are copied. Re-run any time Zotero finds more PDFs (existing copies are skipped).
"""
import os, shutil, sqlite3, tempfile, csv

ZDIR = os.path.expanduser(r"~\Zotero")
tmp = os.path.join(tempfile.gettempdir(), "zotero_copy.sqlite")
for suffix in ("", "-wal", "-shm"):  # recent changes live in the write-ahead log; copy it too
    src = os.path.join(ZDIR, "zotero.sqlite" + suffix)
    if os.path.exists(src): shutil.copy2(src, tmp + suffix)
    elif os.path.exists(tmp + suffix): os.remove(tmp + suffix)
c = sqlite3.connect(tmp)
q = """
SELECT v.value AS screen_id, ai.key AS att_key, ia.path
FROM itemData d
JOIN fields f ON f.fieldID = d.fieldID AND f.fieldName = 'callNumber'
JOIN itemDataValues v ON v.valueID = d.valueID
JOIN itemAttachments ia ON ia.parentItemID = d.itemID AND ia.contentType = 'application/pdf'
JOIN items ai ON ai.itemID = ia.itemID
WHERE v.value LIKE 'R0%'
"""
# fallback: items saved as NEW Zotero items (no Call Number) are matched to the screen ID by DOI
need = {r["doi"].lower(): r["screen_id"] for r in csv.DictReader(open("data/processed/fulltext_needed.csv", encoding="utf-8"))
        if r["doi"] not in ("", "NA")}
q_doi = """
SELECT lower(v.value) AS doi, ai.key AS att_key, ia.path
FROM itemData d
JOIN fields f ON f.fieldID = d.fieldID AND f.fieldName = 'DOI'
JOIN itemDataValues v ON v.valueID = d.valueID
JOIN itemAttachments ia ON ia.parentItemID = d.itemID AND ia.contentType = 'application/pdf'
JOIN items ai ON ai.itemID = ia.itemID
"""
by_id = list(c.execute(q))
seen = {r[0] for r in by_id}
by_doi = [(need[doi], key, path) for doi, key, path in c.execute(q_doi) if doi in need and need[doi] not in seen]
os.makedirs("data/raw/pdfs", exist_ok=True)
log, copied = [], 0
for sid, key, path in by_id + by_doi:
    src = os.path.join(ZDIR, "storage", key, path[len("storage:"):]) if path and path.startswith("storage:") else (path or "")
    dest = os.path.join("data/raw/pdfs", sid + ".pdf")
    status = "exists"
    if not os.path.exists(dest):
        try:
            with open(src, "rb") as fh:
                ok = fh.read(4) == b"%PDF"
            if ok:
                shutil.copy2(src, dest); copied += 1; status = "copied"
            else:
                status = "not_pdf"
        except OSError as e:
            status = f"missing ({e.__class__.__name__})"
    log.append({"screen_id": sid, "zotero_file": src, "status": status})
with open("data/processed/zotero_pdf_log.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "zotero_file", "status"]); w.writeheader(); w.writerows(log)
print(f"Zotero PDF attachments for screened items: {len(log)} | newly copied: {copied} | total in data/raw/pdfs: {len(os.listdir('data/raw/pdfs'))}")
