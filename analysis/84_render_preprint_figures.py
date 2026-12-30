"""Render the pages that hold each queued preprint figure, ready for reading.

Locating the right page matters more than it sounds: a first attempt that
scored pages on the figure number alone sent back a temperature plot for
P00010, whose infarct data is in Fig 3. So the anchor here is the caption
itself - a line that opens with a figure label and goes on to mention an
infarct measurement. The page carrying that caption is rendered, and so are its
neighbours, because journals and preprint servers disagree about whether the
caption sits above, below or on a page of its own.

Pages are rendered at 300 dpi to data/raw/preprint_figures/ and indexed with
the reason they were chosen. Nothing is measured here.
"""
import argparse, csv, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, "data", "processed", "sr_preprints", "digitize_queue.csv")
DEST = os.path.join(ROOT, "data", "raw", "preprint_figures")
INDEX = os.path.join(ROOT, "data", "processed", "sr_preprints", "figure_pages.csv")
DPI = 300

MEASURE = re.compile(
    r"infarct|infarction|lesion volume|ischemi[ac] (?:core|volume|area)|TTC|"
    r"brain (?:damage|injury) (?:volume|size)", re.I)
# a caption opener: "Figure 3", "Fig. 3A", "Fig 3:" at a line start or after a blank
CAPTION = re.compile(r"(?:^|\n)\s*(Fig(?:ure)?\.?\s*(\d+)[A-Za-z]?|Table\s*(\d+))\b", re.I)
COVER = re.compile(r"Posted Date|DOI: https://doi\.org/10\.21203")


def captions_on(txt):
    """Figure numbers whose caption on this page also names a measurement."""
    out = set()
    for m in CAPTION.finditer(txt):
        num = m.group(2) or m.group(3)
        tail = txt[m.end(): m.end() + 400]
        if MEASURE.search(tail):
            out.add(num)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated screen_ids to render")
    ap.add_argument("--max-pages", type=int, default=3)
    args = ap.parse_args()
    import pymupdf

    os.makedirs(DEST, exist_ok=True)
    want = set(args.only.split(",")) if args.only else None
    by_study = {}
    for r in csv.DictReader(open(QUEUE, encoding="utf-8")):
        if want and r["study_id"] not in want:
            continue
        by_study.setdefault(r["study_id"], []).append(r)

    out = []
    for sid, groups in sorted(by_study.items()):
        pdf = os.path.join(ROOT, "data", "raw", "preprints", sid + ".pdf")
        if not os.path.exists(pdf):
            out.append({"study_id": sid, "page": "", "path": "", "why": "no PDF held"})
            continue
        doc = pymupdf.open(pdf)
        try:
            targets = set()
            for g in groups:
                m = re.search(r"(\d+)", g.get("figure_id") or "")
                if m:
                    targets.add(m.group(1))
            texts = [p.get_text() for p in doc]
            imgs, plates = [], []
            for pg in doc:
                has_any, has_plate = False, False
                for im in pg.get_images(full=True):
                    has_any = True
                    info = doc.extract_image(im[0])
                    if info["width"] > 300 and info["height"] > 300:
                        has_plate = True; break
                imgs.append(has_any); plates.append(has_plate)
            score = [0] * len(doc)
            for i, txt in enumerate(texts):
                caps = captions_on(txt)
                if caps:
                    # a caption naming a measurement: this page, and its neighbours,
                    # are where the plot is
                    hit = 6 if (targets & caps) else 4
                    for j in (i - 1, i, i + 1):
                        if 0 <= j < len(doc):
                            score[j] = max(score[j], hit - (0 if j == i else 1))
                if MEASURE.search(txt):
                    score[i] += 1
            for i in range(len(doc)):
                if plates[i]:
                    # a page carrying a real plate is a candidate on its own:
                    # P00022 keeps its figures on text-heavy pages, so an
                    # end-block rule that looks for bare image pages misses them
                    score[i] += 4
                    # ...but a plate whose own caption names the measurement is
                    # the one we want. Without this, P00048's HPLC chromatogram
                    # outranked its infarct figure purely by being Figure 1.
                    if MEASURE.search(texts[i]):
                        score[i] += 5
                elif imgs[i]:
                    score[i] += 2
                else:
                    # a page with no image at all cannot be digitised, however
                    # well its caption scores
                    score[i] = 0
                if i == 0 and COVER.search(texts[0]):
                    score[0] = 0
            # Many preprints (bioRxiv in particular) keep the captions in the body
            # and put the plates in a block at the end, in figure order. When that
            # block exists, map the target figure number onto its Nth page.
            tail = []
            for i in range(len(doc) - 1, -1, -1):
                if plates[i] and len(texts[i].strip()) < 400:
                    tail.append(i)
                elif tail:
                    break
            tail.reverse()
            if tail and targets:
                for t in targets:
                    k = int(t) - 1
                    if 0 <= k < len(tail):
                        score[tail[k]] = max(score[tail[k]], 8)

            ranked = sorted((s, i) for i, s in enumerate(score) if s > 0)
            ranked = [(s, i) for s, i in sorted(ranked, key=lambda x: (-x[0], x[1]))]
            if not ranked:
                ranked = [(0, i) for i in range(len(doc)) if imgs[i]][: args.max_pages]
            for s, i in ranked[: args.max_pages]:
                name = "%s_p%02d.png" % (sid, i + 1)
                path = os.path.join(DEST, name)
                if not os.path.exists(path):
                    doc[i].get_pixmap(dpi=DPI).save(path)
                out.append({"study_id": sid, "page": i + 1,
                            "path": os.path.relpath(path, ROOT).replace("\\", "/"),
                            "why": "score %d%s" % (
                                s, ", plate" if plates[i] else (", image" if imgs[i] else ""))})
        finally:
            doc.close()

    # A --only run must not wipe the rest of the index: merge, replacing only
    # the studies this run touched.
    if os.path.exists(INDEX):
        touched = {r["study_id"] for r in out}
        kept = [r for r in csv.DictReader(open(INDEX, encoding="utf-8"))
                if r["study_id"] not in touched]
        out = kept + out
    out.sort(key=lambda r: (r["study_id"], int(r["page"]) if str(r["page"]).isdigit() else 0))
    with open(INDEX, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["study_id", "page", "path", "why"])
        w.writeheader(); w.writerows(out)
    print("%d studies, %d pages indexed at %d dpi"
          % (len(by_study), sum(1 for r in out if r["path"]), DPI))
    miss = [r["study_id"] for r in out if not r["path"]]
    if miss:
        print("no pages for: %s" % miss)


if __name__ == "__main__":
    sys.exit(main())
