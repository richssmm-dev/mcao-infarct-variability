# Third reading of implausible digitised values (protocol amendment 2026-12-22)

These groups already have a digitised value, but a statistical screen suggests the reading may be of the WRONG
OBJECT: another panel, another group, another measure, or a different unit. Each group tells you in
`what_looks_wrong` why it was flagged. Your task is to look at the figure again and either confirm the value or
replace it. A confirmation is a perfectly good outcome: some articles genuinely report unusual values.

Do not search the web. Unlike the blind validation, here you MAY and SHOULD read the article: the Results text and
the figure caption are what tell you which panel and which group the value belongs to.

Procedure, for each group of each item (key in `data/processed/extraction/screen_batches.json`):
1. Read the figure caption and the part of the Results that mentions it
   (`python analysis/30_render_pdf_page.py "<source>" all --text --noimg --noref`, or read the .txt file).
   Identify exactly which panel and which bar correspond to this control group.
2. Render and measure that panel:
   `python analysis/34_figure_tool.py crop "<source>" --page N --box x0,y0,x1,y1 --dpi 400 --out <group_id>_S`,
   open the PNG with the Read tool, read the pixels, and convert with
   `python analysis/34_figure_tool.py calc --y0 <px> <value> --y1 <px> <value> --pts <px> <px>`.
3. Check the unit: a figure may plot a fraction where the text gives a percentage, or mm3 where the text gives
   percentage of hemisphere. Record the unit of the AXIS in `unit`, exactly as printed.
4. If the article itself reports the number for this group in the text or in a table, use that number and set
   `value_source` to "text" or "table": a published number always beats a digitised one.
5. Write to `out` with the Write tool (UTF-8, no fences):
   {"screen_id": "...", "groups": [{"group_id": "...", "figure_id": "...", "panel": "...", "image": "<png>", "page": N,
     "calibration": {"p0": px, "v0": value, "p1": px, "v1": value, "scale": "linear|log"},
     "mean": value, "dispersion_value": value, "dispersion_type": "...", "unit": "<axis unit as printed>",
     "value_source": "figure|text|table", "verdict": "confirmed|corrected|unreadable",
     "what_was_wrong": "max 15 words, empty if confirmed", "confidence_0_to_1": x, "note": ""}]}

Reply with ONE line only: `<key>: <n articles>/<n items>; confirmed <a>, corrected <b>, unreadable <c>`.
