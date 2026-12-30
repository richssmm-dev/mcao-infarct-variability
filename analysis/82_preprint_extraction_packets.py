"""Reduce each preprint's full text to a compact extraction packet.

Reading 215 whole manuscripts is not practical, and is not how the main sample
was handled either. This pulls out the passages that carry the fields the
dictionary asks for - species and strain, occlusion method and duration,
anaesthesia, group labels, n per group, the infarct values and their unit, and
whether error bars are SD or SEM - plus every figure caption that mentions an
infarct measurement, since in the main sample 62% of the values came from
figures rather than text.

Nothing is decided here. The packet only puts the relevant sentences in front
of a reader; the figure captions tell the reader which figure to queue for
digitisation. Every packet keeps the character offsets of its quotes so any
extracted value can be checked against the text it came from.
"""
import argparse, csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXTDIR = os.path.join(ROOT, "data", "processed", "sr_preprints", "text")
SRC = os.path.join(ROOT, "data", "processed", "preprints_set_aside.csv")
INDEX = os.path.join(ROOT, "data", "processed", "sr_preprints", "text_index.csv")
OUTDIR = os.path.join(ROOT, "data", "processed", "sr_preprints", "packets")
EXTRACTED = os.path.join(ROOT, "data", "processed", "sr_preprints", "extraction")

CUES = {
    "species": r"\b(?:mice|mouse|rats?|C57BL/?6[A-Za-z]*|BALB/?c|ICR|CD-?1|Sprague[- ]?Dawley|SD rats?|Wistar|Long[- ]?Evans|gerbil)\b",
    "sex_weight": r"\b(?:male|female|both sexes)\b[^.]{0,120}?\b(?:\d{2,3}\s*[-\u2013]\s*\d{2,3}\s*g|\d{2,3}\s*g|weeks? old|months? old)\b",
    "occlusion": r"\b(?:intraluminal|intralumenal|filament|suture|monofilament|nylon|silicon[e]?[- ]coated|poly-?L-?lysine|Doccol|craniectomy|electrocoagulat\w+|distal MCA|dMCAO|tandem)\b",
    "duration": r"\b(?:\d{1,3})\s*(?:min|minutes|h|hours?)\b[^.]{0,60}?\b(?:occlusion|ischemi|ischaemi|MCAO|reperfusion)\b",
    "permanence": r"\b(?:permanent|transient|pMCAO|tMCAO|reperfus\w+)\b",
    "anaesthesia": r"\b(?:isoflurane|sevoflurane|halothane|ketamine|xylazine|chloral hydrate|pentobarbital|urethane|avertin|tribromoethanol|propofol)\b",
    "unit": r"\b(?:mm\s*3|mm\u00b3|cubic millimet\w+|%\s*(?:of\s*)?(?:the\s*)?(?:contralateral|ipsilateral|hemisphere|total brain|brain volume)|percent\w*\s+of\s+(?:the\s+)?(?:contralateral|hemisphere))",
    "dispersion": r"\b(?:mean\s*\u00b1\s*(?:SEM|S\.E\.M|SD|S\.D|standard (?:error|deviation))|expressed as mean|data are (?:presented|shown|expressed) as|error bars?)\b[^.]{0,120}",
    "edema_corr": r"\b(?:edema[- ]corrected|oedema[- ]corrected|corrected for (?:brain )?(?:edema|oedema|swelling)|Swanson)\b",
}
GROUP = re.compile(
    r"\b(?:sham|control|vehicle|saline|normal saline|PBS|untreated|model group|MCAO group|"
    r"I/?R group|ischemi[ac] group|DMSO|placebo|naive)\b", re.I)
NSIZE = re.compile(r"\b(?:n\s*=\s*\d+|\d+\s+(?:mice|rats|animals)\s+(?:per|in each)\s*group)", re.I)
INFARCT = re.compile(r"infarct|infarction|lesion volume|ischemi[ac] (?:core|volume|area)|TTC", re.I)
NUM = re.compile(r"\d")
FIGCAP = re.compile(r"(?:^|\n)\s*(?:Fig(?:ure)?\.?\s*\d+[A-Za-z]?\b|Table\s*\d+\b)[^\n]{0,600}", re.I)
FIGREF = re.compile(r"\b(?:Fig(?:ure)?s?\.?\s*|Table\s*)(\d+)\s*([A-Za-z](?:\s*[-,\u2013]\s*[A-Za-z])?)?", re.I)
VOLSTMT = re.compile(r"infarct\s+(?:volume|size|area|ratio)|lesion\s+volume|ischemi[ac]\s+(?:volume|core)", re.I)
SENT = re.compile(r"[^.!?\n]{15,400}[.!?]")


def sentences(txt):
    return [(m.start(), m.group().strip()) for m in SENT.finditer(txt)]


def pick(sents, pattern, limit, need_number=False):
    rx = re.compile(pattern, re.I)
    out, seen = [], set()
    for pos, s in sents:
        if len(out) >= limit:
            break
        if not rx.search(s):
            continue
        if need_number and not NUM.search(s):
            continue
        key = s[:80].lower()
        if key in seen:
            continue
        seen.add(key)
        out.append((pos, re.sub(r"\s+", " ", s)))
    return out


def build(sid, meta, txt):
    sents = sentences(txt)
    lines = ["### %s | %s | %s | %s" % (sid, meta["year"], meta["journal"], meta["doi"]),
             "TI: %s" % re.sub(r"\s+", " ", meta["title"])[:300], ""]

    for label, pat in CUES.items():
        hits = pick(sents, pat, 3, need_number=(label in ("duration", "sex_weight")))
        if hits:
            lines.append("[%s]" % label)
            lines += ["  @%d %s" % (p, s) for p, s in hits]

    gi = [(p, s) for p, s in sents if GROUP.search(s) and (NSIZE.search(s) or INFARCT.search(s))]
    if gi:
        lines.append("[groups_and_n]")
        lines += ["  @%d %s" % (p, re.sub(r"\s+", " ", s)) for p, s in gi[:12]]

    iv = [(p, s) for p, s in sents if INFARCT.search(s) and NUM.search(s)]
    if iv:
        lines.append("[infarct_values]")
        lines += ["  @%d %s" % (p, re.sub(r"\s+", " ", s)) for p, s in iv[:14]]

    refs = {}
    for pos, snt in sents:
        if not VOLSTMT.search(snt):
            continue
        for m in FIGREF.finditer(snt):
            tag = ("Table " if snt[m.start():m.start() + 5].lower() == "table"
                   else "Fig ") + m.group(1) + (m.group(2) or "").replace(" ", "")
            refs.setdefault(tag, []).append(pos)
    if refs:
        lines.append("[figure_holding_infarct_value]")
        lines += ["  %s (cited %dx, first @%d)" % (t, len(p), p[0])
                  for t, p in sorted(refs.items(), key=lambda kv: -len(kv[1]))[:6]]

    caps = [re.sub(r"\s+", " ", m.group()).strip() for m in FIGCAP.finditer(txt)
            if INFARCT.search(m.group())]
    seen, keep = set(), []
    for c in caps:
        k = c[:60].lower()
        if k not in seen:
            seen.add(k); keep.append(c)
    if keep:
        lines.append("[figure_captions_with_infarct]")
        lines += ["  %s" % c[:420] for c in keep[:8]]

    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch-size", type=int, default=12,
                    help="packets per batch file")
    ap.add_argument("--all", action="store_true",
                    help="rebuild packets for every preprint, extracted ones included")
    args = ap.parse_args()
    os.makedirs(OUTDIR, exist_ok=True)
    meta = {r["screen_id"]: r for r in csv.DictReader(open(SRC, encoding="utf-8"))}
    idx = [r for r in csv.DictReader(open(INDEX, encoding="utf-8"))
           if not r["error"] and r["has_body"] == "Y"]

    done = set()
    if not args.all:
        import glob as _g
        for f in _g.glob(os.path.join(EXTRACTED, "*.json")):
            for st in json.load(open(f, encoding="utf-8")).get("studies", []):
                if st.get("eligible") is not None:
                    done.add(st["screen_id"])

    packets = {}
    for r in idx:
        sid = r["screen_id"]
        if sid in done:
            continue
        path = os.path.join(TEXTDIR, sid + ".txt")
        if not os.path.exists(path):
            continue
        txt = open(path, encoding="utf-8").read()
        packets[sid] = build(sid, meta[sid], txt)

    sids = sorted(packets)
    batches = [sids[i:i + args.batch_size] for i in range(0, len(sids), args.batch_size)]
    for batch in batches:
        name = "pk_" + batch[0]
        with open(os.path.join(OUTDIR, name + ".txt"), "w", encoding="utf-8") as fh:
            fh.write("EXTRACTION BATCH %s -- %d preprints: %s .. %s\n\n"
                     % (name, len(batch), batch[0], batch[-1]))
            fh.write("\n".join(packets[s] for s in batch))
    with open(os.path.join(OUTDIR, "batches.json"), "w", encoding="utf-8") as fh:
        json.dump({"pk_" + b[0]: b for b in batches}, fh, indent=1)
    sizes = [len(packets[s]) for s in sids]
    print("%d packets in %d batches (%d already extracted, skipped); "
          "median %d chars, max %d"
          % (len(sids), len(batches), len(done),
             sorted(sizes)[len(sizes) // 2] if sizes else 0, max(sizes) if sizes else 0))


if __name__ == "__main__":
    sys.exit(main())
