# High-resolution re-reading of short error bars (protocol amendment 2026-12-17)

These groups were already digitised, but their error bar is short (dispersion under 8% of the mean). The blind validation against published values showed a median relative error of 10.7% for the dispersion of such groups, against 1.4-2.7% for longer bars: a short bar spans only a few pixels at the resolution used. You read mean and dispersion again at high resolution. Do not search the web.

The previous reading is given to you as `previous_mean` / `previous_dispersion`. Treat it as a sanity check only: measure independently, and do not adjust your pixels to match it. If your value differs a lot, say so in `note` — that is information, not an error.

Procedure, for each group of each item (key in `data/processed/extraction/hires_batches.json`):
1. Find the panel (`figure_id`); `previous_page` gives the PDF page when known.
2. Crop **tightly around the one panel** and render at 600 dpi:
   `python analysis/34_figure_tool.py crop "<source>" [--page N] --box x0,y0,x1,y1 --dpi 600 --grid 25 --out <group_id>_H`
   The box is in fractions of the page; narrow it until the bar of interest and the axis ticks fill most of the image. Open the printed PNG with the Read tool. If the panel still looks small, crop again, tighter.
3. Read in pixels: the two axis ticks used for calibration, the top of the control bar (or centre of the point), and the **end of the error bar**. For a short bar, read the outer edge of the cap if there is one, and say which convention you used in `note`.
4. Convert with `python analysis/34_figure_tool.py calc --y0 <px> <value> --y1 <px> <value> --pts <px> <px>`. Never estimate a value by eye.
5. Write to `out` with the Write tool (UTF-8, no fences):
   {"screen_id": "...", "groups": [{"group_id": "...", "figure_id": "...", "image": "<png>", "page": N, "dpi": 600,
     "calibration": {"p0": px, "v0": value, "p1": px, "v1": value, "scale": "linear|log"},
     "mean_px": px, "err_px": px, "mean": value, "dispersion_value": value, "dispersion_type": "...",
     "px_per_errorbar": <pixels between bar top and error-bar end>, "confidence_0_to_1": x,
     "agrees_with_previous": true|false, "note": ""}]}
   `px_per_errorbar` records how many pixels the measurement rests on; it is what tells us whether the re-reading actually helped.
6. If the error bar cannot be resolved even at 600 dpi (absent, hidden by the bar, or fewer than ~4 px), set dispersion_value null and explain in note. A null is better than a guess.

Reply with ONE line only: `<key>: <n articles>/<n items>; groups re-read <a>, dispersion unresolved <b>; median px per error bar <c>`.
