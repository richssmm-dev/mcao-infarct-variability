"""Re-measure the error bar of an already-read group, programmatically.

The first digitisation pass changed method halfway: the early readings were
eyeballed from enlarged crops and the later ones made by thresholding the panel
and profiling it row by row. The D1/D2 comparison showed the eyeballed readings
run long on the dispersion, because the bar's own top outline gets merged into
the whisker. This script re-measures only the whisker, for the groups whose
first reading was eyeballed.

It takes the panel identification and the calibration from the existing D1
record, so nothing about which bar is the control group is decided again here.
Starting from D1's own mean_px it finds the bar's horizontal extent, walks up
the column and reports every horizontal run above the bar top, with a proposal
for which one is the cap.

The proposal is a proposal. The reader still has to accept or override it, and
the script says why it chose what it chose so that can be judged. A run is
proposed as the cap when it sits at the top of an unbroken narrow stem that
reaches down to the bar, is centred on the bar within a few pixels and is
narrower than the bar but wider than the stem. Significance glyphs fail the
stem test, because a gap separates them from the whisker.

Usage:
  python analysis/93_reread_dispersion.py <group_id> [--rows]
  python analysis/93_reread_dispersion.py --list
  python analysis/93_reread_dispersion.py --batch [n]
"""
import glob
import io
import json
import os
import sys

import numpy as np
import pymupdf

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIG = os.path.join(HERE, "data", "processed", "sr_preprints", "digitized")

PROFILED = ("row profile", "profile", "threshold", "pixel run", "run of",
            "probe", "column profile")


def load_pass(prefix):
    """group_id -> (record, screen_id) for every group of a given pass."""
    out = {}
    for f in sorted(glob.glob(os.path.join(DIG, prefix + "_*.json"))):
        d = json.load(io.open(f, encoding="utf-8"))
        for g in d["groups"]:
            out[g["group_id"]] = g
    return out


def to_reread():
    """The groups whose D1 was eyeballed and that have no programmatic reading."""
    d1, d2 = load_pass("D1"), load_pass("D2")
    out = []
    for gid, g in sorted(d1.items()):
        note = (g.get("note") or "").lower()
        if any(w in note for w in PROFILED):
            continue                      # D1 already used the profile
        if gid in d2:
            continue                      # a programmatic D2 exists
        if g.get("mean_px") in (None, "") or g.get("err_px") in (None, ""):
            continue                      # points or a box plot, nothing to redo
        out.append(gid)
    return out, d1


def image(path):
    pm = pymupdf.Pixmap(os.path.join(HERE, path))
    a = np.frombuffer(pm.samples, dtype=np.uint8)
    a = a.reshape(pm.height, pm.width, pm.n).astype(int)
    return a


def ink(a, cut=215):
    """Anything that is not near-white: dark outlines and coloured fills alike."""
    return a[..., :3].mean(axis=2) < cut


def walk_up(m, x0, x1, start):
    """Where does this bar's column stop being a bar, going up from `start`?

    A solid bar is filled across. A white bar with an outline is empty inside
    and carries ink only at its two walls, and its top is a solid line, so the
    test has to accept either: filled across, or ink at both edges. Testing
    only for fill stops at the first white row inside an outlined bar and puts
    the top several pixels too low, which matters when the whisker is short.

    Returns two rows: the one that carries the bar's value, and the first
    inked row of the bar, which is where a search for the whisker has to
    start. On an outlined bar those differ by half the line's thickness, and
    scanning from the value row would leave the upper half of the bar's own
    top line sitting in the whisker's way.

    The value row: On a solid bar that is the
    first inked row, because the fill's edge is the value. On an outlined bar
    it is the middle of the top line, because a stroke is drawn centred on the
    path it follows, so half of it sits above the value. Taking the outer edge
    on an outlined bar lengthens every whisker by half the line's thickness,
    which is nothing on a long whisker and a third of a short one.
    """
    w = x1 - x0 + 1

    def filled(y):
        return m[y, x0:x1 + 1].sum() >= w * 0.7

    def walled(y):
        seg = m[y, x0:x1 + 1]
        return bool(seg[0] and seg[-1])

    y = start
    while y > 0 and (filled(y) or walled(y)):
        y -= 1
    edge = y + 1
    # how thick is the solid line at the top, and is there hollow bar below it?
    z = edge
    while z < start and filled(z):
        z += 1
    thick = z - edge
    hollow = any(walled(q) and not filled(q) for q in range(z, min(z + 12, start + 1)))
    if hollow and 1 < thick <= 14:
        return edge + (thick - 1) / 2.0, edge
    return float(edge), edge


def runs_of(flags):
    out, s = [], None
    for i, v in enumerate(flags):
        if v and s is None:
            s = i
        if not v and s is not None:
            out.append((s, i - 1)); s = None
    if s is not None:
        out.append((s, len(flags) - 1))
    return out


def measure(g, want_rows=False, bar=None, cut=215):
    a = image(g["image"])
    m = ink(a, cut)
    cal = g["calibration"]
    if cal.get("axis") == "x" and bar is None:
        return {"skip": "horizontal bars; re-measure by hand"}
    top = int(round(g["mean_px"]))
    base = int(round(cal["p0"]))
    if bar is not None:
        # The reader has named the bar's columns, because the panel defeated
        # the automatic search: colour-coded neighbours, a photograph above the
        # axis, bars that do not reach a baseline. Take the bar as given and
        # find its own top inside those columns.
        bx0, bx1 = bar
        top, scan = walk_up(m, bx0, bx1, min(top + 6, base - 2))

    # the bar's horizontal extent, taken a little way inside it so the top
    # outline's anti-aliasing cannot widen or narrow the answer
    probe_row = min(int(round(top)) + 6, base - 2)

    def reaches(s, e):
        """A bar carries ink all the way down to the baseline. A stem, a
        gridline, a glyph or a neighbour's whisker does not."""
        seg = m[probe_row:max(base - 3, probe_row + 1), s:e + 1]
        if not len(seg):
            return 0.0
        filled = seg.sum(axis=1) >= (e - s + 1) * 0.7
        walled = seg[:, 0] & seg[:, -1]
        return float((filled | walled).mean())

    if bar is None:
        if not m[probe_row].any():
            return {"skip": "no ink on the row below the recorded bar top"}
        cand = [(s, e) for s, e in runs_of(m[probe_row]) if 8 <= e - s <= 260]
        cand = [(s, e) for s, e in cand if reaches(s, e) >= 0.9]
        if not cand:
            return {"skip": "no run below the recorded bar top reaches the "
                            "baseline"}
        # Which run is this group's bar? Panels put bars side by side and some
        # colour each one differently, so the widest run at a given row is
        # often a neighbour, not the bar that was read. Walk each candidate up
        # its own column to where its ink begins and keep the one whose own top
        # is nearest the recorded mean: that is what identifies the bar the
        # reader measured.
        scored = []
        for s, e in cand:
            t_, sc_ = walk_up(m, s, e, probe_row)
            scored.append((abs(t_ - top), t_, sc_, s, e))
        scored.sort()
        _, own_top, scan, bx0, bx1 = scored[0]
        if abs(own_top - top) > 6:
            return {"skip": "no bar whose own top is within 6 px of the "
                            "recorded mean (nearest is %d, recorded %d)"
                            % (own_top, top)}
        top = own_top
        probe_row = min(int(round(top)) + 6, base - 2)
    bc = (bx0 + bx1) / 2.0
    bw = bx1 - bx0 + 1

    # every horizontal run in the bar's column band, from the bar top upward
    band = slice(max(bx0 - 6, 0), bx1 + 7)
    rows = []
    topi = int(scan)
    y = topi - 1
    while y > max(topi - 320, 0):
        xs = np.nonzero(m[y, band])[0]
        if len(xs):
            x0 = int(xs.min()) + band.start
            x1 = int(xs.max()) + band.start
            rows.append((y, len(xs), x0, x1))
        else:
            rows.append((y, 0, None, None))
        y -= 1
    rows.reverse()

    # group the rows into blocks of ink and gaps
    blocks, cur = [], None
    for y, n, x0, x1 in rows:
        if n:
            if cur is None:
                cur = [y, y, n, x0, x1]
            else:
                cur[1] = y
                cur[2] = max(cur[2], n)
                cur[3] = min(cur[3], x0); cur[4] = max(cur[4], x1)
        else:
            if cur is not None:
                blocks.append(cur); cur = None
    if cur is not None:
        blocks.append(cur)

    # the stem: the block that touches the bar top and is narrow
    prop, why = None, []
    if blocks:
        last = blocks[-1]
        ys = [r for r in rows if last[0] <= r[0] <= last[1]]
        touches = last[1] >= scan - 2
        # The stem is what the block looks like where it meets the bar, not the
        # widest thing in it: cap and stem belong to the same block of ink, so
        # judging the block by its maximum width calls every capped whisker
        # "too wide".
        foot = [r[1] for r in ys[-3:]] if len(ys) >= 3 else [r[1] for r in ys]
        # Where the whisker is short the stem can be a single row, and the row
        # touching the bar is widened by the junction's anti-aliasing, so the
        # narrowest of the last few rows is the honest stem width. The test for
        # "is this a stem at all" still uses the median, which one stray narrow
        # row cannot fake.
        stem_w = int(min(foot)) if foot else 0
        stem_like = (int(np.median(foot)) if foot else 0) <= max(bw * 0.45, 10)
        if touches and stem_like:
            wide = max(stem_w * 2, stem_w + 4)
            capped = [r for r in ys if r[1] >= wide]
            if capped:
                # the cap is the uppermost unbroken stretch of wide rows
                run, prev = [capped[0]], capped[0][0]
                for r in capped[1:]:
                    if r[0] == prev + 1:
                        run.append(r); prev = r[0]
                    else:
                        break
                cap = (run[0][0] + run[-1][0]) / 2.0
                cw = max(r[1] for r in run)
                off = abs(((min(r[2] for r in run) + max(r[3] for r in run))
                           / 2.0) - bc)
                prop = {"cap_px": cap, "cap_width": cw, "stem_width": stem_w,
                        "off_centre": round(off, 1),
                        "err_px": round(top - cap, 1)}
                why.append("cap is the top of an unbroken stem that reaches the bar")
                if off > 6:
                    why.append("WARNING cap is %.1f px off the bar's centre" % off)
                if cw >= bw * 0.95:
                    why.append("WARNING cap is as wide as the bar")
                if len(blocks) > 1:
                    why.append("note %d separate blocks of ink above the bar; "
                               "the others were not considered" % len(blocks))
            else:
                why.append("a stem reaches the bar but widens nowhere: no cap")
        else:
            why.append("where it meets the bar the nearest block is %d px wide "
                       "against a bar of %d%s" % (
                           stem_w, bw,
                           "" if touches else ", and it does not touch the bar"))

    out = {"bar_x": (bx0, bx1), "bar_centre": bc, "bar_width": bw,
           "bar_top": top, "blocks": blocks, "proposal": prop, "why": why}
    if want_rows:
        out["rows"] = [r for r in rows if r[1]]
    return out


def show(gid, g, want_rows=False, bar=None, cut=215):
    cal = g["calibration"]
    k = (cal["v1"] - cal["v0"]) / float(cal["p0"] - cal["p1"])
    r = measure(g, want_rows, bar, cut)
    print("== %s  %s  %s" % (gid, g.get("figure_id"), g.get("panel")))
    print("   %s  page %s" % (g["image"], g.get("page")))
    if "skip" in r:
        print("   SKIP %s" % r["skip"]); return
    print("   bar x %d..%d (w %d, centre %.1f), recorded top %d" %
          (r["bar_x"][0], r["bar_x"][1], r["bar_width"], r["bar_centre"], r["bar_top"]))
    print("   ink blocks above the bar (y0, y1, widest, x0, x1):")
    for b in r["blocks"]:
        print("     %4d..%-4d w%-4d x %d..%d" % (b[0], b[1], b[2], b[3], b[4]))
    for w in r["why"]:
        print("   %s" % w)
    p = r["proposal"]
    if p:
        print("   PROPOSAL cap %.1f, stem w%d, cap w%d, off-centre %.1f" %
              (p["cap_px"], p["stem_width"], p["cap_width"], p["off_centre"]))
        print("   err_px %.1f -> %.4g   (D1 had %.1f -> %.4g)" %
              (p["err_px"], p["err_px"] * k, g["err_px"], g["err_px"] * k))
        d = abs(p["err_px"] - g["err_px"]) / max(abs(g["err_px"]), 1e-9)
        print("   change %.1f%%  %s" % (d * 100, "within tolerance" if d <= 0.10 else "OUTSIDE"))
    if want_rows:
        for y, n, x0, x1 in r["rows"]:
            print("     row %d  n%-4d %d..%d" % (y, n, x0, x1))


def validate():
    """Check the proposal against the groups that already have a hand-made
    programmatic second reading. Those D2 whiskers were measured by eye on the
    row profile, so they are the standard this script has to reproduce before
    its answers on the untouched groups can be trusted."""
    d1, d2 = load_pass("D1"), load_pass("D2")
    hit = miss = skip = 0
    for gid, g in sorted(d1.items()):
        note = (g.get("note") or "").lower()
        if any(w in note for w in PROFILED) or gid not in d2:
            continue
        if g.get("err_px") in (None, "") or d2[gid].get("err_px") in (None, ""):
            continue
        r = measure(g)
        c1, c2 = g["calibration"], d2[gid]["calibration"]
        k1 = (c1["v1"] - c1["v0"]) / float(c1["p0"] - c1["p1"])
        k2 = (c2["v1"] - c2["v0"]) / float(c2["p0"] - c2["p1"])
        ref = abs(d2[gid]["err_px"] * k2)
        if "skip" in r or not r.get("proposal"):
            skip += 1
            print("  %-12s no proposal   (hand D2 %.4g)" % (gid, ref))
            continue
        got = abs(r["proposal"]["err_px"] * k1)
        d = abs(got - ref) / max(ref, 1e-9)
        ok = d <= 0.10
        hit += ok; miss += not ok
        print("  %-12s script %.4g vs hand D2 %.4g  (%.0f%%) %s"
              % (gid, got, ref, d * 100, "ok" if ok else "DIFFERS"))
    n = hit + miss
    print("\n  agrees with the hand reading in %d of %d proposals (%.3f); "
          "%d gave no proposal" % (hit, n, hit / n if n else 0, skip))


def write_records():
    """Write an R1 record for every group the script can measure on its own.

    R1 is a third pass, not an edit: the D1 file stays exactly as it was, so
    the eyeballed reading and the one that replaces it are both on disk and the
    change is auditable. Groups the script declines are left for a hand reading
    and get no R1 file here.
    """
    todo, d1 = to_reread()
    # Keep anything a reader measured by hand: those groups are here because
    # the script could not do them, and a later run must not quietly replace
    # a reader's measurement with its own.
    kept, byhand = {}, set()
    for f in glob.glob(os.path.join(DIG, "R1_*.json")):
        doc = json.load(io.open(f, encoding="utf-8"))
        for g in doc["groups"]:
            if (g.get("note") or "").startswith("Hand re-reading"):
                kept.setdefault(g["group_id"].split("_")[0], []).append(g)
                byhand.add(g["group_id"])
    by_study, moved = dict(kept), []
    for gid in todo:
        if gid in byhand:
            continue
        g = d1[gid]
        r = measure(g)
        if "skip" in r or not r.get("proposal"):
            continue
        p = r["proposal"]
        c = g["calibration"]
        k = (c["v1"] - c["v0"]) / float(c["p0"] - c["p1"])
        rec = dict(g)
        rec["mean_px"] = r["bar_top"]
        rec["err_px"] = p["err_px"]
        rec["confidence_0_to_1"] = 0.85
        rec["note"] = (
            "Programmatic re-reading of the whisker. The first reading of this "
            "group was made by eye on an enlarged crop and the D1/D2 comparison "
            "showed that method runs long, because the bar's own top outline "
            "gets read as part of the whisker. The panel, the control group and "
            "the calibration are unchanged from the first reading; only the "
            "whisker was measured again, by analysis/93_reread_dispersion.py. "
            "Bar x %d to %d, width %d; bar top %d; cap centred on %.1f, %d px "
            "wide over a %d px stem. Whisker %.1f px against the %.1f px of the "
            "first reading, %.4g against %.4g in the panel's own units."
            % (r["bar_x"][0], r["bar_x"][1], r["bar_width"], r["bar_top"],
               p["cap_px"], p["cap_width"], p["stem_width"], p["err_px"],
               g["err_px"], abs(p["err_px"] * k), abs(g["err_px"] * k)))
        by_study.setdefault(gid.split("_")[0], []).append(rec)
        if r["bar_top"] != g["mean_px"]:
            moved.append((gid, g["mean_px"], r["bar_top"],
                          abs((r["bar_top"] - g["mean_px"]) * k)))
    for sid, groups in sorted(by_study.items()):
        out = {"screen_id": sid, "pass": "R1", "groups": groups}
        f = os.path.join(DIG, "R1_%s.json" % sid)
        io.open(f, "w", encoding="utf-8").write(
            json.dumps(out, ensure_ascii=False, indent=1))
    print("wrote %d groups over %d studies"
          % (sum(len(v) for v in by_study.values()), len(by_study)))
    print("the measured bar top differs from the first reading in %d of them:"
          % len(moved))
    for gid, a_, b_, du in sorted(moved, key=lambda r: -r[3]):
        print("  %-12s %d -> %d  (%.3g in units)" % (gid, a_, b_, du))


def main():
    todo, d1 = to_reread()
    if "--write" in sys.argv:
        write_records(); return
    if "--validate" in sys.argv:
        validate(); return
    if "--list" in sys.argv:
        print("%d groups to re-read" % len(todo))
        for gid in todo:
            print(" ", gid, d1[gid]["image"])
        return
    if "--batch" in sys.argv:
        i = sys.argv.index("--batch")
        n = int(sys.argv[i + 1]) if len(sys.argv) > i + 1 else len(todo)
        done = json.load(io.open(os.path.join(DIG, "..", "reread_done.json"),
                                 encoding="utf-8")) if os.path.exists(
            os.path.join(DIG, "..", "reread_done.json")) else []
        left = [g for g in todo if g not in done]
        for gid in left[:n]:
            show(gid, d1[gid])
            print()
        print("-- %d of %d still to re-read" % (len(left), len(todo)))
        return
    gid = sys.argv[1]
    if gid not in d1:
        print("no D1 record for %s" % gid); return
    bar = None
    if "--bar" in sys.argv:
        i = sys.argv.index("--bar")
        bar = (int(sys.argv[i + 1]), int(sys.argv[i + 2]))
    cut = 215
    if "--cut" in sys.argv:
        cut = int(sys.argv[sys.argv.index("--cut") + 1])
    show(gid, d1[gid], "--rows" in sys.argv, bar, cut)


if __name__ == "__main__":
    main()
