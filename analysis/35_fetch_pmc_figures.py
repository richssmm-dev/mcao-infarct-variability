"""35_fetch_pmc_figures.py
Figure images for articles whose full text came from Europe PMC / PMC (text files carry figure legends only), needed
for assisted digitisation. For each such article in data/processed/extraction/digitize_queue.csv the PMC article page
(https://pmc.ncbi.nlm.nih.gov/articles/<PMCID>/, open access) is read and every figure image it links on the NCBI CDN
(https://cdn.ncbi.nlm.nih.gov/pmc/blobs/...jpg) is downloaded. (Europe PMC's /bin/ file links return 403 to scripts.)
File names keep the publisher's name, which normally contains the figure number (e.g. ..._Fig3_HTML.jpg).
Output: data/raw/figures/<screen_id>/<file> (git-ignored) and data/processed/extraction/figure_files.csv
Run: python analysis/35_fetch_pmc_figures.py
"""
import csv, json, os, re, time, urllib.request

Q = json.load(open("data/processed/extraction/queue_v2.json", encoding="utf-8"))
files = {x["screen_id"]: x["file"] for p in Q.values() for x in p}
need = sorted({r["study_id"] for r in csv.DictReader(open("data/processed/extraction/digitize_queue.csv", encoding="utf-8"))})
H = {"User-Agent": "Mozilla/5.0 (mcao-review)"}
log = []
for sid in need:
    f = files[sid]
    m = re.search(r"PMC(\d+)", f)
    if not f.endswith(".txt") or not m: continue
    pmc = "PMC" + m.group(1)
    os.makedirs(f"data/raw/figures/{sid}", exist_ok=True)
    try:
        html = urllib.request.urlopen(urllib.request.Request(f"https://pmc.ncbi.nlm.nih.gov/articles/{pmc}/", headers=H), timeout=60).read().decode("utf-8", "replace")
    except Exception as e:
        log.append({"screen_id": sid, "label": "", "path": "", "status": f"page_error {e.__class__.__name__}"}); continue
    urls = list(dict.fromkeys(re.findall(r"https://cdn\.ncbi\.nlm\.nih\.gov/pmc/blobs/[^\"' ]+?\.(?:jpe?g|png|gif)", html)))
    if not urls: log.append({"screen_id": sid, "label": "", "path": "", "status": "no_figures_on_page"})
    for u in urls:
        name = u.rsplit("/", 1)[1]
        path = f"data/raw/figures/{sid}/{name}"
        if not os.path.exists(path):
            try:
                data = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60).read()
                open(path, "wb").write(data)
            except Exception:
                log.append({"screen_id": sid, "label": name, "path": "", "status": "download_failed"}); continue
            time.sleep(0.3)
        log.append({"screen_id": sid, "label": name, "path": path, "status": "ok"})
    time.sleep(1.5)
with open("data/processed/extraction/figure_files.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["screen_id", "label", "path", "status"]); w.writeheader(); w.writerows(log)
ok = {r["screen_id"] for r in log if r["status"] == "ok"}
print(f"text-source articles: {len({r['screen_id'] for r in log})} | with figures {len(ok)} | images {sum(r['status'] == 'ok' for r in log)}"
      f" | problems {sum(r['status'] != 'ok' for r in log)}")
