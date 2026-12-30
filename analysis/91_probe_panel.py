"""Report a bar panel's axis, ticks, bars and error caps in page pixels.

Written for the second digitisation pass, where the same measurement has to be
repeated on dozens of panels. It only measures; it decides nothing. The reader
still has to say which tick is which value, which bar is the control and
whether a horizontal run above a bar is an error cap, a significance bracket or
a data point.

Usage: python analysis/91_probe_panel.py <png> <x0> <y0> <x1> <y1>
  x0..x1, y0..y1  the panel's bounding box in page pixels
"""
import sys
import numpy as np
import pymupdf


def runs_of(mask, lo):
    out, s = [], None
    for i, v in enumerate(mask):
        if v > lo and s is None:
            s = i
        if v <= lo and s is not None:
            out.append((s, i - 1)); s = None
    if s is not None:
        out.append((s, len(mask) - 1))
    return out


def main():
    png, x0, y0, x1, y1 = sys.argv[1], *map(int, sys.argv[2:6])
    pm = pymupdf.Pixmap(png)
    a = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width, pm.n).astype(int)
    g = a[..., :3].mean(axis=2)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    dark = g < 150
    h = y1 - y0

    # the y axis: the tallest dark column in the left third of the box
    col = dark[y0:y1, x0:x0 + (x1 - x0) // 3].sum(axis=0)
    ax = int(np.argmax(col)) + x0
    print("axis x=%d  dark rows=%d of %d" % (ax, col.max(), h))

    # ticks: short dark runs just left of the axis, at several offsets
    for off in (3, 6):
        t = dark[:, ax - off - 11:ax - off].sum(axis=1)
        rs = [(s + e) / 2 for s, e in runs_of(t[y0:y1], 3)]
        print("  ticks (offset %d): %s" % (off, [round(r + y0, 1) for r in rs]))

    # the baseline: the widest dark row in the lower part of the box
    row = dark[y0:y1, x0:x1].sum(axis=1)
    base = int(np.argmax(row[h // 2:])) + h // 2 + y0
    print("baseline y=%d  dark cols=%d of %d" % (base, row[base - y0], x1 - x0))

    # bars: columns right of the axis that are filled for many rows
    sat = (np.abs(R - G) > 28) | (np.abs(G - B) > 28) | (np.abs(R - B) > 28)
    for nm, m in (("dark", dark), ("coloured", sat)):
        c = m[y0:base - 3, ax + 3:x1].sum(axis=0)
        bars = [(s + ax + 3, e + ax + 3) for s, e in runs_of(c, (base - y0) * 0.12)
                if e - s > 6]
        if not bars:
            continue
        print(" ", nm, "bars:")
        for bx0, bx1 in bars:
            inner = m[y0:base - 3, bx0 + 3:bx1 - 2]
            full = np.nonzero(inner.sum(axis=1) > (bx1 - bx0 - 6) * 0.75)[0]
            top = full.min() + y0 if len(full) else None
            cap = None
            if top is not None:
                w = dark[y0:top, bx0 - 16:bx1 + 16].sum(axis=1)
                hits = [(s + y0, e + y0) for s, e in runs_of(w, 7)]
                cap = hits[-1] if hits else None
            print("    x %d..%d  top=%s  runs above top=%s"
                  % (bx0, bx1, top, cap))


if __name__ == "__main__":
    sys.exit(main())
