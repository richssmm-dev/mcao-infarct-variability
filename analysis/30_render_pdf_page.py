"""30_render_pdf_page.py
Helper for the extraction agents: renders PDF pages as PNG images (PyMuPDF) so numbers can be checked on the page image
when the text layer is broken (e.g. '±' printed as '6' and '=' as '5' in some publisher fonts, or garbled Chinese fonts).
Also prints the text layer of the same pages with page markers.
Usage:  python analysis/30_render_pdf_page.py <pdf> <pages|all> [--dpi 110] [--text] [--noimg] [--noref]
        --noref: stop the text output at the reference list (References / REFERENCES / Literature Cited / 参考文献)
        pages: "3" or "2-4" or "1,5"
Images go to data/raw/pdf_pages/<pdf name>_p<NN>.png (git-ignored); their paths are printed one per line.
"""
import os, re, sys
import pymupdf

pdf, spec = sys.argv[1], sys.argv[2]
dpi = int(sys.argv[sys.argv.index("--dpi") + 1]) if "--dpi" in sys.argv else 110
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
pages = []
for part in ([] if spec == "all" else spec.split(",")):
    a, _, b = part.partition("-")
    pages += list(range(int(a), int(b or a) + 1))
out = "data/raw/pdf_pages"; os.makedirs(out, exist_ok=True)
base = os.path.splitext(os.path.basename(pdf))[0]
with pymupdf.open(pdf) as doc:
    if spec == "all": pages = list(range(1, doc.page_count + 1))
    for p in pages:
        if not 1 <= p <= doc.page_count: print(f"page {p} out of range (1-{doc.page_count})"); continue
        if "--noimg" not in sys.argv:
            path = f"{out}/{base}_p{p:02d}.png"
            doc[p - 1].get_pixmap(dpi=dpi).save(path)
            print(os.path.abspath(path).replace("\\", "/"))
        if "--text" in sys.argv:
            t = doc[p - 1].get_text()
            m = re.search(r"^\s*(References|REFERENCES|Literature Cited|参考文献)\s*$", t, re.M) if "--noref" in sys.argv else None
            print(f"=== PAGE {p} TEXT ===\n{t[:m.start()] if m else t}")
            if m:
                print(f"=== REFERENCE LIST STARTS ON PAGE {p}: text output stopped (tables/figure legends after this point, if any, need page images) ===")
                break
