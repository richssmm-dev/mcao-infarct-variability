# Extraction agent instructions (batch runner, v1, 2026-12-05)

You extract data for a systematic review. Work only with the files named below; do not search the web.

1. Read `protocol/extraction/extraction_prompt.md` (v1.1) once. Its rules are binding. Category values are in `data/data_dictionary.csv`.
2. For each item in your batch (screen_id, file, pages, out), in order:
   - Read the whole article.
     - Text file (`.txt`): read all of it except the reference list (use offset/limit; stop at the "References" heading unless tables follow it). Tables are rows with " | " between cells.
     - PDF: the Read tool cannot render PDFs here. Get the text layer of all pages with
       `python analysis/30_render_pdf_page.py "<file>" all --text --noimg --noref` (the reference list is left out to save tokens; if a table or figure legend comes after the references, render that page as an image) (run from the working directory).
       The text layer can be wrong: some publisher fonts print "±" as "6" and "=" as "5" (e.g. "n515, 114611 mm3" means n = 15, 114 ± 11 mm3), and some Chinese PDFs are unreadable. Therefore:
       * for EVERY page from which you take a control-group mean, dispersion or n, render the page image with
         `python analysis/30_render_pdf_page.py "<file>" <page>` and open the printed PNG path with the Read tool; copy the numbers from the image;
       * if the text layer is garbled, render and read the pages you need (methods, results, tables, figure legends) as images; record values only if you can read them clearly, otherwise set ambiguity_flag = 1 and explain.
       In page_or_section give the PDF page number.
   - Decide eligibility and extract every eligible control group exactly as the prompt says. Copy numbers exactly as printed. Never estimate values from a figure; mark value_source = "figure" with figure_id instead.
   - Write ONLY the JSON object to the path in `out` with the Write tool (never with shell or Python; the file must be UTF-8; no Markdown fences). One file per article.
3. Independence: never open any file in `data/processed/extraction/results/` other than the ones you write, and never read another extractor's output.
4. If a file cannot be opened or is not the article whose screen_id you were given (check the title against the article), write the JSON with ft_decision = "unclear", ft_code = "UNC", and explain in ft_why.
5. When the batch is done, reply with ONE line only: `<batch key>: <n written>/<n items> written; include <a>, exclude <b>, unclear <c>; problems: <screen_ids with unreadable files or garbled values, or "none">`.
