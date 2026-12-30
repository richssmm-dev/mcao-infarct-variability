"""List the drawn D2 groups that still need a second reading, blind to D1.

The second reading has to be independent, so this prints only what tells the
reader which group to go and look at - the study, the group id, the figure page
and the panel label from the queue. It never prints D1's calibration points,
pixel positions, converted values, group size or dispersion type, and it never
opens a D1 record for anything but the image path and page number, which are
where to look rather than what was found.

Usage: python analysis/90_next_d2.py [n]
"""
import csv, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "processed", "sr_preprints")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    drawn = [r for r in csv.DictReader(
        open(os.path.join(SRC, "d2_sample.csv"), encoding="utf-8"))
        if r["in_d2"] == "yes"]
    unusable = {r["study_id"] for r in csv.DictReader(
        open(os.path.join(SRC, "digitize_unreadable.csv"), encoding="utf-8"))}
    done = set()
    for f in glob.glob(os.path.join(SRC, "digitized", "D2_*.json")):
        for g in json.load(open(f, encoding="utf-8"))["groups"]:
            done.add(g["group_id"])
    where = {}                                  # group -> (image, page) only
    for f in glob.glob(os.path.join(SRC, "digitized", "D1_*.json")):
        for g in json.load(open(f, encoding="utf-8"))["groups"]:
            where[g["group_id"]] = (g.get("image", ""), g.get("page", ""))
    panel = {r["group_id"]: r["group_label"] for r in csv.DictReader(
        open(os.path.join(SRC, "digitize_queue.csv"), encoding="utf-8"))}
    todo = [r for r in drawn
            if r["group_id"] not in done and r["study_id"] not in unusable]
    print("%d of %d drawn groups still to read" % (len(todo), len(drawn)))
    for r in sorted(todo, key=lambda r: r["group_id"])[:n]:
        img, page = where.get(r["group_id"], ("", ""))
        print("%s  p%-3s %-44s  %s"
              % (r["group_id"], page, img, panel.get(r["group_id"], "")))


if __name__ == "__main__":
    sys.exit(main())
