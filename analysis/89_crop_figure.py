"""Crop and enlarge a region of a rendered figure page, so a small panel can be
read at the same pixel precision as a full-page one.

Usage: python analysis/89_crop_figure.py <png> <x0> <y0> <x1> <y1> [zoom]

The box is given in the ORIGINAL pixel frame of the PNG (the frame the reader
quotes back), and the crop is written to the scratchpad. Pixels read off the
crop map back with:  original = box_origin + crop_pixel / zoom.
"""
import os
import sys

import pymupdf

png, x0, y0, x1, y1 = sys.argv[1], *map(float, sys.argv[2:6])
zoom = float(sys.argv[6]) if len(sys.argv) > 6 else 3.0

doc = pymupdf.open(png)
page = doc[0]
# A PNG opened as a document is laid out in points; convert the pixel box.
ppp = doc[0].rect.width / pymupdf.Pixmap(png).width
clip = pymupdf.Rect(x0 * ppp, y0 * ppp, x1 * ppp, y1 * ppp)
pm = page.get_pixmap(matrix=pymupdf.Matrix(zoom / ppp, zoom / ppp), clip=clip)

out = os.path.join(
    os.environ.get("TEMP", "."), "crop_%s.png" % os.path.basename(png)[:-4])
pm.save(out)
print(out)
print("box %g,%g to %g,%g at zoom %g -> %dx%d px" % (x0, y0, x1, y1, zoom, pm.width, pm.height))
print("original = (%g, %g) + crop_pixel / %g" % (x0, y0, zoom))
