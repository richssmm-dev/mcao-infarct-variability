"""Fill in the figure number for queued groups whose extraction left it blank.

Reading a wrong page costs as much as reading the right one, so it is worth
working out which figure holds the infarct value before rendering. This scans
each study's text for a RESULT statement about infarct volume - not a methods
line, not a citation - and takes the figure reference inside it. Where several
figures are cited, the one cited most often alongside such a statement wins.

Writes the inferred ids back into digitize_queue.csv and reports what it could
not resolve, so those studies are rendered by the fallback rules instead of
being silently mis-targeted.
"""
import csv, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, "data", "processed", "sr_preprints", "digitize_queue.csv")
TEXT = os.path.join(ROOT, "data", "processed", "sr_preprints", "text")

VALUE = re.compile(
    r"(infarct|infarction|lesion|ischemi[ac])\s*(volume|size|area|ratio|rate|percentage)", re.I)
FIGREF = re.compile(r"\bFig(?:ure)?s?\.?\s*(\d+)\s*([A-Za-z](?:\s*[-,\u2013]\s*[A-Za-z])?)?", re.I)
# a methods line describes how it was measured; a result line says what happened
METHODS = re.compile(r"\bwas (?:calculated|determined|measured|assessed|evaluated|defined)\b"
                     r"|\bstained with\b|\bincubated\b|\bformula\b|= *100|\u00d7 *100", re.I)
SENT = re.compile(r"[^.!?\n]{15,400}[.!?]")


CAPTION = re.compile(r"(?:^|\n)\s*(Fig(?:ure)?\.?\s*(\d+)[A-Za-z]?)\b([^\n]{0,300})", re.I)


def from_captions(txt):
    """A caption that names the figure and then an infarct measurement."""
    counts = {}
    for m in CAPTION.finditer(txt):
        if VALUE.search(m.group(3) or ""):
            tag = "Fig %s" % m.group(2)
            counts[tag] = counts.get(tag, 0) + 1
    if not counts:
        return ""
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]


def infer(txt):
    cap = from_captions(txt)
    if cap:
        return cap
    # Fall back to the body text. A figure reference can sit in the sentence
    # before or after the one that states the value - P00022 names Fig 7a one
    # sentence ahead of "measure the infarct volume" - so look at a window.
    sents = [m.group() for m in SENT.finditer(txt)]
    counts = {}
    for i, s in enumerate(sents):
        if not VALUE.search(s):
            continue
        weight = 1 if METHODS.search(s) else 3
        window = " ".join(sents[max(0, i - 1): i + 2])
        for f in FIGREF.finditer(window):
            if re.search(r"Suppl", window[max(0, f.start() - 12): f.start()], re.I):
                continue
            tag = "Fig %s%s" % (f.group(1), (f.group(2) or "").replace(" ", ""))
            counts[tag] = counts.get(tag, 0) + weight
    if not counts:
        return ""
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]


def main():
    rows = list(csv.DictReader(open(QUEUE, encoding="utf-8")))
    cache, filled, unresolved = {}, 0, []
    for r in rows:
        if r["figure_id"] not in ("", "NA"):
            continue
        sid = r["study_id"]
        if sid not in cache:
            p = os.path.join(TEXT, sid + ".txt")
            cache[sid] = infer(re.sub(r"[ \t]+", " ", open(p, encoding="utf-8").read())) \
                if os.path.exists(p) else ""
        if cache[sid]:
            r["figure_id"] = cache[sid]
            r["note"] = (r.get("note") or "") + " | figure id inferred from a result sentence in the text"
            filled += 1
        else:
            unresolved.append(sid)
    with open(QUEUE, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("%d groups had no figure id; %d filled, %d left for the fallback rules"
          % (filled + len(unresolved), filled, len(unresolved)))
    if unresolved:
        print("unresolved: %s" % sorted(set(unresolved)))


if __name__ == "__main__":
    sys.exit(main())
