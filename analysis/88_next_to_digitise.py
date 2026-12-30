"""List the best unread figure page per pending study, highest score first.

The index is stored sorted by study and page so it reads naturally, which is
not the order the pages should be read in. This picks the top-scoring page for
each study that still has an unread control group.

A study counts as done only when every group the queue lists for it has a D1
record, not merely when the study has one. Tracking studies rather than groups
once hid three second control groups - P00115's vehicle arm, P00235's vlPOA
arm and P00245's sham-stimulated arm - behind a first group that had been read,
and the pending list reported zero while they were still outstanding.
"""
import csv, json, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "processed", "sr_preprints")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    done = set()
    for f in glob.glob(os.path.join(SRC, "digitized", "D1_*.json")):
        for g in json.load(open(f, encoding="utf-8"))["groups"]:
            done.add(g["group_id"])
    unread = {r["study_id"] for r in csv.DictReader(
        open(os.path.join(SRC, "digitize_unreadable.csv"), encoding="utf-8"))}
    pending = {}                      # study -> group ids still to read
    for r in csv.DictReader(open(os.path.join(SRC, "digitize_queue.csv"), encoding="utf-8")):
        if r["group_id"] in done or r["study_id"] in unread:
            continue
        pending.setdefault(r["study_id"], []).append(r["group_id"])
    best = {}
    for r in csv.DictReader(open(os.path.join(SRC, "figure_pages.csv"), encoding="utf-8")):
        sid = r["study_id"]
        if sid not in pending or not r["path"]:
            continue
        m = re.search(r"score (\d+)", r["why"] or "")
        sc = int(m.group(1)) if m else 0
        if sid not in best or sc > best[sid][0]:
            best[sid] = (sc, r["path"], r["page"])
    order = sorted(pending, key=lambda s: (-best.get(s, (0,))[0], s))
    print("%d studies pending, %d groups"
          % (len(order), sum(len(v) for v in pending.values())))
    for sid in order[:n]:
        sc, path, page = best.get(sid, (0, "no figure page indexed", "-"))
        print("%s  p%-3s score %-3d %s  [%s]"
              % (sid, page, sc, path, ", ".join(pending[sid])))


if __name__ == "__main__":
    sys.exit(main())
