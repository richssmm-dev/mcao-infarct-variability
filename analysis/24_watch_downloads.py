"""24_watch_downloads.py
Watches the PI's Downloads folder. Every new PDF is identified against the list of full texts still to obtain,
renamed to <screen_id>.pdf and moved to data/raw/pdfs/. Nothing is downloaded by this script.
Identification, in order (first match wins):
  0. the file is named <screen_id>.pdf (saved that way by the browser helper) and that article is pending
  1. a DOI printed on pages 1-2 that belongs to an article opened by 23_open_capes_batch.py
  2. a DOI printed on pages 1-2 that belongs to exactly one pending article
  3. the file name contains the DOI suffix (e.g. Springer 's00221-002-1147-0.pdf')
  4. the first 10 words of exactly one pending title appear on page 1
PDFs that match nothing stay in Downloads and are listed as 'unmatched' in the log.
Log: data/processed/downloads_matched_log.csv. The Excel/Markdown guide is refreshed every 5 files and on exit.
Run:  python analysis/24_watch_downloads.py            (watch until Ctrl+C; files from the last 2 h are included)
      python analysis/24_watch_downloads.py --once     (process what is there now and stop)
      python analysis/24_watch_downloads.py --hours 24 (also include older downloads)
"""
import argparse, csv, json, os, re, shutil, subprocess, sys, time
from datetime import datetime
import pymupdf
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DL = os.environ.get("WATCH_DIR", os.path.join(os.path.expanduser("~"), "Downloads"))
DEST, LOG, STATE = "data/raw/pdfs", "data/processed/downloads_matched_log.csv", "data/processed/capes_open_state.json"
DOI_RX = re.compile(r"10\.\d{4,9}/[^\s\"'<>()\[\]]+", re.I)
norm = lambda t: re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def pending():
    have = {f[:-4] for d in (DEST, "data/raw/pdfs_oa") if os.path.isdir(d) for f in os.listdir(d) if f.endswith(".pdf")}
    rows = [r for r in csv.DictReader(open("data/processed/fulltext_needed.csv", encoding="utf-8"))
            if r["fulltext_route"] == "PI to obtain" and r["screen_id"] not in have]
    opened = set(json.load(open(STATE, encoding="utf-8"))["opened"]) if os.path.exists(STATE) else set()
    return rows, opened


def identify(path, rows, opened):
    try:
        doc = pymupdf.open(path)
        p1 = doc[0].get_text() if doc.page_count else ""
        p12 = p1 + (doc[1].get_text() if doc.page_count > 1 else "")
        doc.close()
    except Exception as e:
        return None, f"unreadable ({e.__class__.__name__})"
    m = re.fullmatch(r"(R\d{5})(?: \(\d+\))?\.pdf", os.path.basename(path))  # saved by the browser helper as <screen_id>.pdf
    if m and m.group(1) in {r["screen_id"] for r in rows}: return m.group(1), "named_screen_id"
    by_doi = {r["doi"].lower(): r["screen_id"] for r in rows if r["doi"] not in ("", "NA")}
    found = {d.lower().rstrip(".,;:") for d in DOI_RX.findall(p12)}
    hits = [by_doi[d] for d in found if d in by_doi]
    hit_open = [s for s in hits if s in opened]
    if len(set(hit_open)) == 1: return hit_open[0], "doi_in_pdf_opened_batch"
    if len(set(hits)) == 1: return hits[0], "doi_in_pdf"
    fname = os.path.basename(path).lower()
    hit_fn = [s for d, s in by_doi.items() if len(d.split("/", 1)[-1]) > 6 and d.split("/", 1)[-1].replace("/", "_") in fname.replace("/", "_")]
    if len(hit_fn) == 1: return hit_fn[0], "doi_in_filename"
    mp = re.search(r"1-s2\.0-(S[0-9X]+)-main", os.path.basename(path), re.I)  # Elsevier file name carries the PII
    if mp:
        hit_p = [r["screen_id"] for r in rows if r["doi"].lower().startswith("10.1016/s")
                 and re.sub(r"[^a-z0-9]", "", r["doi"].split("/", 1)[1].lower()) == mp.group(1).lower()]
        if len(hit_p) == 1: return hit_p[0], "elsevier_pii_in_filename"
    n1 = norm(p1)
    hit_t = [r["screen_id"] for r in rows if len(norm(r["title"]).split()) >= 5 and " ".join(norm(r["title"]).split()[:10]) in n1]
    if len(hit_t) == 1: return hit_t[0], "title_on_page1"
    # 5. word overlap (handles Greek letters, sub/superscripts): >= 95% of the title words on pages 1-2, titles >= 8 words,
    #    and a clear margin over the next pending article
    n12 = set(norm(p12).split())
    sc = sorted(((sum(x in n12 for x in w) / len(w), r["screen_id"]) for r in rows
                 for w in [norm(r["title"]).split()] if len(w) >= 8), reverse=True)
    if sc and sc[0][0] >= 0.95 and (len(sc) == 1 or sc[1][0] <= sc[0][0] - 0.05): return sc[0][1], "title_word_overlap"
    return None, "unmatched" + (f" (ambiguous: {sorted(set(hits or hit_t))})" if (hits or hit_t) else "")


def log_row(**kw):
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["time", "download_file", "screen_id", "method", "status"])
        if new: w.writeheader()
        w.writerow(kw)


def refresh_guide():
    subprocess.run([sys.executable, "analysis/22_download_guide.py"], check=False)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--once", action="store_true"); ap.add_argument("--hours", type=float, default=2)
    a = ap.parse_args()
    os.makedirs(DEST, exist_ok=True)
    seen, moved, since = set(), 0, time.time() - a.hours * 3600
    print(f"Watching {DL} (PDFs from the last {a.hours:g} h). Ctrl+C to stop.")
    try:
        while True:
            rows, opened = pending()
            for f in sorted(os.listdir(DL)):
                p = os.path.join(DL, f)
                if p in seen or not f.lower().endswith(".pdf") or not os.path.isfile(p) or os.path.getmtime(p) < since:
                    continue
                s1 = os.path.getsize(p); time.sleep(1)
                if os.path.getsize(p) != s1: continue  # still downloading
                with open(p, "rb") as fh:
                    if fh.read(4) != b"%PDF": seen.add(p); continue
                seen.add(p)
                sid, how = identify(p, rows, opened)
                now = datetime.now().isoformat(timespec="seconds")
                if sid:
                    shutil.move(p, os.path.join(DEST, sid + ".pdf")); moved += 1
                    log_row(time=now, download_file=f, screen_id=sid, method=how, status="moved")
                    print(f"  {f}  ->  {DEST}/{sid}.pdf  [{how}]")
                    rows = [r for r in rows if r["screen_id"] != sid]
                    if moved % 5 == 0: refresh_guide()
                else:
                    log_row(time=now, download_file=f, screen_id="", method=how, status="left in Downloads")
                    print(f"  {f}: not identified, left in Downloads [{how}]")
            if a.once: break
            time.sleep(3)
    except KeyboardInterrupt:
        pass
    print(f"Moved {moved} PDF(s) this session."); refresh_guide()


if __name__ == "__main__":
    main()
