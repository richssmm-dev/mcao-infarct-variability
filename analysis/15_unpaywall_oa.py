"""15_unpaywall_oa.py
Phase 4 prep: open-access status from the Unpaywall API for full texts not available in Europe PMC.
The contact e-mail required by Unpaywall is read from the environment variable UNPAYWALL_EMAIL and is never
written to any file. Only metadata is retrieved here (no PDF is downloaded).
Input : data/processed/fulltext_needed.csv
Output: data/processed/unpaywall_oa.csv (screen_id, doi, is_oa, oa_status, host_type, version, license, pdf_url, landing_url)
Run   : UNPAYWALL_EMAIL=... python -I analysis/15_unpaywall_oa.py   (resumable: already-queried DOIs are skipped)
"""
import csv, json, os, time, urllib.parse, urllib.request, urllib.error

email = os.environ.get("UNPAYWALL_EMAIL")
if not email:
    raise SystemExit("set UNPAYWALL_EMAIL")
out = "data/processed/unpaywall_oa.csv"
fields = ["screen_id", "doi", "is_oa", "oa_status", "host_type", "version", "license", "pdf_url", "landing_url", "error"]
done = {}
if os.path.exists(out):
    done = {r["screen_id"]: r for r in csv.DictReader(open(out, encoding="utf-8"))}
need = [r for r in csv.DictReader(open("data/processed/fulltext_needed.csv", encoding="utf-8"))
        if r["epmc_open_access"] != "Y"]
rows = list(done.values())
for r in need:
    if r["screen_id"] in done:
        continue
    doi = (r["doi"] or "").strip()
    row = {k: "" for k in fields}; row.update(screen_id=r["screen_id"], doi=doi)
    if not doi or doi == "NA":
        row["error"] = "no_doi"; rows.append(row); continue
    url = "https://api.unpaywall.org/v2/" + urllib.parse.quote(doi) + "?email=" + urllib.parse.quote(email)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as resp:
                d = json.load(resp)
            loc = d.get("best_oa_location") or {}
            row.update(is_oa=d.get("is_oa"), oa_status=d.get("oa_status") or "", host_type=loc.get("host_type") or "",
                       version=loc.get("version") or "", license=loc.get("license") or "",
                       pdf_url=loc.get("url_for_pdf") or "", landing_url=loc.get("url_for_landing_page") or "")
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                row["error"] = "not_in_unpaywall"; break
            time.sleep(2 * (attempt + 1)); row["error"] = f"http_{e.code}"
        except Exception as e:
            time.sleep(2 * (attempt + 1)); row["error"] = type(e).__name__
    rows.append(row)
    time.sleep(0.12)
    if len(rows) % 200 == 0:
        with open(out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)
oa = [x for x in rows if str(x["is_oa"]) == "True"]
print(f"queried {len(rows)} | OA {len(oa)} | with direct PDF URL {sum(1 for x in oa if x['pdf_url'])} | "
      f"no DOI {sum(1 for x in rows if x['error'] == 'no_doi')} | errors {sum(1 for x in rows if x['error'] not in ('', 'no_doi', 'not_in_unpaywall'))}")
