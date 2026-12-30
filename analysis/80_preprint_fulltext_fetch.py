"""Fetch the open-access full text of each advancing preprint from the server
that published it.

Routes, chosen by DOI prefix, each resolved through an open API or the
publisher's own documented endpoint - no aggregator, no mirror:

  10.21203  Research Square  Crossref text-mining link -> /article/<id>/v<n>.pdf
  10.1101   bioRxiv          api.biorxiv.org for the version -> .full.pdf
  10.22541  Authorea         Crossref link (a direct PDF)
  10.20944  Preprints.org    /manuscript/<id>/v<n>/download
  other                      Europe PMC fullTextXML when the probe found one

Every file lands in data/raw/preprints/<screen_id>.<ext> and every attempt is
written to the manifest with its URL, status, byte count and sha256, so any
number extracted later traces back to the exact document it came from.
"""
import argparse, csv, hashlib, json, os, re, sys, time
import urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "processed", "preprints_set_aside.csv")
PROBE = os.path.join(ROOT, "data", "processed", "sr_preprints", "retrieval_probe.csv")
DEST = os.path.join(ROOT, "data", "raw", "preprints")
MANIFEST = os.path.join(ROOT, "data", "processed", "sr_preprints", "fulltext_manifest.csv")
UA = "systematic-review-bot/1.0 (open API client)"
FIELDS = ["screen_id", "doi", "server", "route", "url", "status", "bytes",
          "sha256", "path", "error"]


def get(url, timeout=120, accept=None):
    h = {"User-Agent": UA}
    if accept:
        h["Accept"] = accept
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as fh:
        return fh.status, fh.read()


def crossref_links(doi):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    _, body = get(url, timeout=60)
    return json.loads(body.decode("utf-8"))["message"].get("link", []) or []


def resolve(doi, probe_row):
    """Return (route, url) for this DOI, or raise."""
    if doi.startswith("10.21203/"):
        for l in crossref_links(doi):
            m = re.search(r"/article/(rs-[0-9A-Za-z.]+)/v(\d+)", l.get("URL", ""))
            if m:
                return ("research_square",
                        "https://www.researchsquare.com/article/%s/v%s.pdf" % m.groups())
        raise RuntimeError("no Research Square article id in Crossref")

    if doi.startswith("10.1101/"):
        _, body = get("https://api.biorxiv.org/details/biorxiv/" + doi, timeout=60)
        coll = json.loads(body.decode("utf-8")).get("collection") or []
        ver = coll[-1].get("version", "1") if coll else "1"
        return ("biorxiv",
                "https://www.biorxiv.org/content/%sv%s.full.pdf" % (doi, ver))

    if doi.startswith("10.20944/"):
        m = re.match(r"10\.20944/preprints(\d+\.\d+)\.v(\d+)", doi)
        if m:
            return ("preprints_org",
                    "https://www.preprints.org/manuscript/%s/v%s/download" % m.groups())
        raise RuntimeError("unexpected Preprints.org DOI shape")

    for l in crossref_links(doi):
        u = l.get("URL", "")
        if u.lower().endswith(".pdf") or l.get("content-type") == "application/pdf":
            return ("crossref_link", u)

    if probe_row.get("in_epmc") == "Y" and probe_row.get("epmc_id"):
        return ("epmc_xml",
                "https://www.ebi.ac.uk/europepmc/webservices/rest/%s/fullTextXML"
                % probe_row["epmc_id"])
    raise RuntimeError("no open-access route found")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="stop after N new fetches")
    ap.add_argument("--retry-failed", action="store_true",
                    help="also retry rows whose last attempt failed")
    args = ap.parse_args()

    os.makedirs(DEST, exist_ok=True)
    rows = {r["screen_id"]: r for r in csv.DictReader(open(SRC, encoding="utf-8"))}
    probe = {r["screen_id"]: r for r in csv.DictReader(open(PROBE, encoding="utf-8"))}
    held = {}
    if os.path.exists(MANIFEST):
        for r in csv.DictReader(open(MANIFEST, encoding="utf-8")):
            if r["status"] == "200" or not args.retry_failed:
                held[r["screen_id"]] = r

    todo = [s for s in sorted(probe) if s not in held
            or (args.retry_failed and held[s]["status"] != "200")]
    print("%d to fetch, %d already retrieved"
          % (len(todo), sum(1 for r in held.values() if r["status"] == "200")), flush=True)

    out = {s: r for s, r in held.items() if r["status"] == "200"}
    for s, r in held.items():
        out.setdefault(s, r)
    fetched = 0
    for sid in todo:
        if args.limit and fetched >= args.limit:
            break
        r = rows[sid]
        rec = dict.fromkeys(FIELDS, "")
        rec.update({"screen_id": sid, "doi": r["doi"], "server": r["journal"]})
        try:
            rec["route"], rec["url"] = resolve(r["doi"], probe[sid])
            status, body = get(rec["url"])
            if body[:5] == b"%PDF-":
                ext = ".pdf"
            elif body.lstrip()[:5] == b"<?xml":
                ext = ".xml"
            else:
                raise RuntimeError("not a PDF or XML (%d bytes, starts %r)"
                                   % (len(body), body[:24]))
            path = os.path.join(DEST, sid + ext)
            with open(path, "wb") as fh:
                fh.write(body)
            rec.update({"status": str(status), "bytes": str(len(body)),
                        "sha256": hashlib.sha256(body).hexdigest(),
                        "path": os.path.relpath(path, ROOT).replace("\\", "/")})
        except Exception as exc:  # noqa: BLE001 - recorded in the manifest
            rec["status"] = str(getattr(exc, "code", "ERR"))
            rec["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:200])
        out[sid] = rec
        fetched += 1
        with open(MANIFEST, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=FIELDS); w.writeheader()
            w.writerows([out[k] for k in sorted(out)])
        if fetched % 10 == 0:
            ok = sum(1 for v in out.values() if v["status"] == "200")
            print("  %d attempted, %d held" % (fetched, ok), flush=True)
        # bioRxiv rate-limits hard; give it a wide berth, others a short one
        time.sleep(20.0 if rec["route"] == "biorxiv" else 2.5)
    ok = sum(1 for v in out.values() if v["status"] == "200")
    print("manifest: %d rows, %d retrieved" % (len(out), ok))


if __name__ == "__main__":
    sys.exit(main())
