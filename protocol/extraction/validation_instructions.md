# Blind validation instructions (protocol amendment 2026-12-16)

You digitise figures whose value is also published as a number elsewhere in the article. You are NOT told that number, and you must not look for it: the point is to measure how accurate figure digitisation is on its own.

**Rule that makes the validation valid:** read ONLY the figure, and only through the masked renders described below.

Blinding is enforced by the tool, not only by your care: `--mask-text` paints white, in the PDF itself, every text
block outside your crop and every block longer than 40 characters anywhere (captions, Results text). Axis ticks and
group labels survive. Use it for every render.

Tools (from the working directory):
- Find the panel: `python analysis/34_figure_tool.py crop "<pdf>" --page N --dpi 80 --grid 100 --mask-text --out find_p<N>`
  renders the whole page with ALL text masked: panels appear as shapes, no number is readable. Step through pages
  until you see the panel described by `figure_id`.
- Measure: `python analysis/34_figure_tool.py crop "<pdf>" --page N --box x0,y0,x1,y1 --dpi 250 --mask-text --out <group_id>_V`
  with a tight box around the panel. Open the printed PNG with the Read tool.
- Convert: `python analysis/34_figure_tool.py calc --y0 <px> <value> --y1 <px> <value> --pts <px> ...`
- For an article whose source is a folder of figure images, pass the image file instead of the PDF (no masking needed:
  the image holds no body text).
- Never run `30_render_pdf_page.py --text`, never open the article's .txt file, and never open anything in
  `data/processed/extraction/`. If a printed value still reaches you somehow, say so in `note`.

For each item of your batch (key in `data/processed/extraction/validation_batches.json`: screen_id, source, groups, out):
1. Find the panel named in `figure_id` and the bar/point of the group in `group_label`.
2. Calibrate the value axis with two labelled ticks, read the pixel of the bar top (or point centre) and of the error-bar end, and convert with calc.
3. Write to `out` with the Write tool (UTF-8, no fences):
   {"screen_id": "...", "groups": [{"group_id": "...", "figure_id": "...", "image": "<png>",
     "calibration": {"p0": px, "v0": value, "p1": px, "v1": value, "scale": "linear|log"},
     "mean_px": px, "err_px": px, "mean": value, "dispersion_value": value,
     "unit": "...", "confidence_0_to_1": x, "note": ""}]}
   If the panel cannot be read, set mean and dispersion_value null and explain in note.

Reply with ONE line only: `<key>: <n articles>/<n items>; groups measured <a>, unreadable <b>`.
