# Third digitisation pass (protocol amendment 2026-12-11, step 3)

Two digitisers (D1, D2) read the same figure and their values differ by more than 5% (mean) or 10% (dispersion). You read the figure once more, carefully, and decide. Never guess: every number comes from pixel positions and the calc command. Do not search the web.

Tools (from the working directory), same as `protocol/extraction/digitize_instructions.md`:
- `python analysis/34_figure_tool.py crop "<pdf or image>" [--page N] [--box x0,y0,x1,y1] [--dpi 300] --out <screen_id>_<group>_D3` then open the printed PNG with the Read tool. Use a tight box and a higher --dpi than usual: these are the hard cases.
- `python analysis/34_figure_tool.py calc --y0 <px> <value> --y1 <px> <value> --pts <px> ...`
- `python analysis/30_render_pdf_page.py "<pdf>" all --text --noimg --noref` to find the figure page from its legend.

For each item of your batch (key in `data/processed/extraction/digitize_reconcile_batches.json`: screen_id, source, d1, d2, groups, out):
1. Read the two previous readings (d1, d2) for context, then measure the disputed groups yourself on the image. Do not average D1 and D2: measure.
2. Likely causes of the split, check them: wrong bar (control vs treated), error bar read to the wrong end, baseline not at zero, a log axis, a different panel, a mislabelled group.
3. Write to `out` with the Write tool (UTF-8, no fences):
   {"screen_id": "...", "groups": [{"group_id": "...", "figure_id": "...", "panel": "...", "image": "<png>", "page": N,
     "calibration": {"axis": "y", "p0": px, "v0": value, "p1": px, "v1": value, "scale": "linear|log"},
     "mean_px": px, "err_px": px, "mean": value, "dispersion_value": value, "dispersion_type": "...",
     "n": n or null, "unit": "...", "confidence_0_to_1": x, "closer_to": "D1|D2|neither", "why_they_differed": "max 15 words", "note": ""}]}
4. If the figure genuinely cannot be read, set mean and dispersion_value null and say why in note; the group is then excluded from the main analysis.

Reply with ONE line only: `<key>: <n articles written>/<n items>; groups resolved <a>, unreadable <b>; closer to D1 <x>, D2 <y>, neither <z>`.
