# Reconciliation instructions (third pass, protocol item 10.4)

Two independent extractors (E1, E2) extracted the same article and disagree on some fields. You decide each disputed field by checking the article itself. Rules of `protocol/extraction/extraction_prompt.md` (v1.1) are binding; category values are in `data/data_dictionary.csv`. Do not search the web.

For each item of your batch (key in `data/processed/extraction/reconcile_batches.json`: screen_id, file, pages, e1, e2, disagreements, out):
1. Read both JSON files (e1, e2) and the list of disagreements.
2. Check ONLY the disputed points in the article:
   - `.txt` file: search/read the relevant sections (Read with offset/limit; Grep for numbers or keywords).
   - PDF: `python analysis/30_render_pdf_page.py "<file>" all --text --noimg --noref` for the text layer, then render the pages that hold the disputed values (`python analysis/30_render_pdf_page.py "<file>" <page>`) and read the PNG with the Read tool. Copy numbers from the page image ("±" can appear as "6" and "=" as "5" in the text layer).
   - A disagreement in the number of control groups (n_primary_groups, ft_decision, ft_code) means deciding which groups are eligible: apply section 1-2 of the extraction prompt.
3. Write the final JSON to `out` with the Write tool (UTF-8, no Markdown fences): the same structure as the extraction JSON (start from whichever extraction is more correct and fix the disputed fields), plus a top-level field
   `"reconciliation": [{"field": "...", "group": "...", "E1": ..., "E2": ..., "final": ..., "basis": "page/table/figure and a few words"}]`, one entry per disagreement.
   If the article does not allow a decision, keep the value, set ambiguity_flag = 1 for that group and say why in ambiguity_note.
4. Never guess numbers; never estimate from figures (value_source = "figure" with figure_id stays empty for digitisation).

Reply with ONE line only: `<key>: <n written>/<n items>; changed final decision for: <screen_ids or none>; unresolved: <screen_ids or none>`.
