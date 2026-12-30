"""34_figure_tool.py
Helper for assisted digitisation (protocol amendment 2026-12-11). Two commands:

  crop  <pdf|image> [--page N] [--box x0,y0,x1,y1] [--dpi 200] [--grid 25] [--out name] [--mask-text]
        --mask-text: blind mode. Paints white over, in the PDF itself before rendering: every text block outside
        --box, and every block of running text anywhere (many words, few digits: captions and body text). Axis ticks, in-plot
        legends and group labels survive inside the box, so calibration stays possible while printed results do not. With no --box all
        text is masked: that is the "find the figure" view, panels visible as shapes, no number readable.
        Renders a PDF page (or opens an image file), optionally crops it (box in FRACTIONS of width/height, e.g.
        0.05,0.10,0.55,0.45), and draws a light pixel grid with coordinates every --grid px (labels every 4 lines) so
        that positions can be read precisely. Saves data/raw/pdf_pages/fig_<name>.png and prints its path and size.
        Pixel coordinates refer to the saved image (origin top-left, y grows downward).

  calc  --y0 <px> <value> --y1 <px> <value> [--log] --pts <px> [<px> ...]
        Linear (or log10) interpolation of axis values from pixel positions: two calibration ticks (pixel, value)
        and any number of measured pixels. Prints one value per measured pixel. Use the y axis for bars/points;
        the same arithmetic works for x with x pixels.
"""
import math, os, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
a = sys.argv[1:]


def opt(name, default=None, n=1):
    if name not in a: return default
    i = a.index(name)
    return a[i + 1] if n == 1 else a[i + 1:i + 1 + n]


if a and a[0] == "crop":
    import pymupdf
    from PIL import Image, ImageDraw
    src, dpi, step = a[1], int(opt("--dpi", 200)), int(opt("--grid", 25))
    box = [float(v) for v in opt("--box").split(",")] if opt("--box") else None
    if src.lower().endswith(".pdf"):
        with pymupdf.open(src) as doc:
            page = doc[int(opt("--page", 1)) - 1]
            if "--mask-text" in sys.argv:  # blind mode: body text is painted over in the PDF itself
                W0, H0 = page.rect.width, page.rect.height
                keep = pymupdf.Rect(box[0] * W0, box[1] * H0, box[2] * W0, box[3] * H0) if box else None
                def is_prose(t):
                    """Running text and captions, as opposed to axis ticks and in-plot legends.
                    Axis tick blocks are often long too (one block holding '0 20 40 60 ...'), and a masked axis
                    would make calibration impossible, so length alone is not enough: a block counts as prose only
                    when it has many words AND few digits among its characters."""
                    t = t.strip()
                    if len(t) <= 40: return False
                    words = len(t.split())
                    dig = sum(c.isdigit() for c in t)
                    alnum = sum(c.isalnum() for c in t) or 1
                    return words >= 8 and dig / alnum < 0.45
                for b in page.get_text("blocks"):
                    r, txt = pymupdf.Rect(b[:4]), (b[4] or "")
                    if keep is None or is_prose(txt) or not r.intersects(keep):
                        page.draw_rect(r, color=None, fill=(1, 1, 1), overlay=True)
            pix = page.get_pixmap(dpi=dpi)
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    else:
        img = Image.open(src).convert("RGB")
    if box:
        x0, y0, x1, y1 = box
        W, H = img.size
        img = img.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
    W, H = img.size
    if max(W, H) > 1600:  # keep the image readable but bounded
        s = 1600 / max(W, H); img = img.resize((int(W * s), int(H * s))); W, H = img.size
    d = ImageDraw.Draw(img, "RGBA")
    for k, x in enumerate(range(0, W, step)):
        d.line([(x, 0), (x, H)], fill=(255, 0, 0, 70 if k % 4 else 140), width=1)
        if k % 4 == 0: d.text((x + 2, 2), str(x), fill=(200, 0, 0, 255))
    for k, y in enumerate(range(0, H, step)):
        d.line([(0, y), (W, y)], fill=(0, 0, 255, 70 if k % 4 else 140), width=1)
        if k % 4 == 0: d.text((2, y + 1), str(y), fill=(0, 0, 200, 255))
    name = opt("--out") or os.path.splitext(os.path.basename(src))[0] + (f"_p{opt('--page', 1)}" if src.lower().endswith(".pdf") else "")
    os.makedirs("data/raw/pdf_pages", exist_ok=True)
    path = os.path.abspath(f"data/raw/pdf_pages/fig_{name}.png").replace("\\", "/")
    img.save(path)
    print(path, f"{W}x{H}px")
elif a and a[0] == "calc":
    (p0, v0), (p1, v1) = [(float(x) for x in opt(k, n=2)) for k in ("--y0", "--y1")]
    lg = "--log" in a
    f = (lambda v: math.log10(v)) if lg else (lambda v: v)
    g = (lambda v: 10 ** v) if lg else (lambda v: v)
    pts = [float(x) for x in a[a.index("--pts") + 1:] if not x.startswith("--")]
    for p in pts:
        val = g(f(v0) + (p - p0) * (f(v1) - f(v0)) / (p1 - p0))
        print(f"{p:g}px -> {val:.4g}")
else:
    print(__doc__)
