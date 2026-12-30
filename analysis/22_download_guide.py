"""22_download_guide.py
Download guide for the full texts the PI must obtain: an Excel checklist and a readable Markdown file.
Columns: #, priority (A = abstract mentions infarct volume/TTC), save-as name, DOI (clickable), title, first author,
year, journal, PMID (clickable), already downloaded (filled from data/raw/pdfs and Zotero copies).
Re-run any time to refresh the 'Já baixado' column. Run: python analysis/22_download_guide.py  (needs openpyxl)
"""
import csv, os
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

smp = {r["sample_id"]: r for r in csv.DictReader(open("data/processed/sample_2000.csv", encoding="utf-8"))}
need = {r["screen_id"]: r for r in csv.DictReader(open("data/processed/fulltext_needed.csv", encoding="utf-8"))}
strat = {r["screen_id"]: r["stratum"] for r in csv.DictReader(open("data/processed/fulltext_two_phase.csv", encoding="utf-8"))}
have = {f[:-4] for d in ("data/raw/pdfs", "data/raw/pdfs_oa") if os.path.isdir(d) for f in os.listdir(d) if f.endswith(".pdf")}
PMC_MAN = "data/processed/fulltext_pmc_manifest.csv"  # full texts already obtained via PMC E-utilities (25_*.py)
pmc_ok = {r["screen_id"] for r in csv.DictReader(open(PMC_MAN, encoding="utf-8")) if r["status"] == "ok"} if os.path.exists(PMC_MAN) else set()
FILTER_CSV = "data/processed/journal_filter_excluded.csv"  # protocol amendment 2026-12-02: IF < 1.0 and not indexed -> not retrieved
jfilter = {r["screen_id"] for r in csv.DictReader(open(FILTER_CSV, encoding="utf-8"))} if os.path.exists(FILTER_CSV) else set()
# protocol amendment 2026-12-02: two-phase full-text sampling activated -> stratum B articles outside the random
# subsample (fulltext_two_phase.csv, selected = False) are no longer retrieved
selected = {r["screen_id"]: r["selected"] == "True" for r in csv.DictReader(open("data/processed/fulltext_two_phase.csv", encoding="utf-8"))}
FT_MAN = "data/processed/fulltext_manifest.csv"  # any full text already in the database (PDF, Europe PMC XML) -> off the lists
ft_ok = {r["screen_id"] for r in csv.DictReader(open(FT_MAN, encoding="utf-8")) if r["status"] == "ok"} if os.path.exists(FT_MAN) else set()
NR_CSV = "data/processed/fulltext_not_retrieved.csv"  # reasonable effort exhausted -> PRISMA 'not retrieved', off the lists
not_ret = {r["screen_id"] for r in csv.DictReader(open(NR_CSV, encoding="utf-8"))} if os.path.exists(NR_CSV) else set()
todo = sorted((s for s, r in need.items() if r["fulltext_route"] == "PI to obtain" and s not in pmc_ok and s not in jfilter
               and s not in have and s not in ft_ok and s not in not_ret
               and selected.get(s, True)), key=lambda s: (strat.get(s, "B"), s))
clean = lambda v: "" if v in (None, "NA") else str(v).strip()
import urllib.parse
KNOWN = {}  # direct PDF links found by title search that the browser could not save (open them manually)
if os.path.exists("data/processed/nodoi_title_search_round2.csv"):
    for f in ("data/processed/nodoi_title_search.csv", "data/processed/nodoi_title_search_round2.csv"):
        for t in csv.DictReader(open(f, encoding="utf-8")):
            if t["found"] == "yes": KNOWN[t["screen_id"]] = t["url"]
LANDING = {}  # round 3 (title search): legit PDF link or the article's own page (journal / Wanfang / CNKI / BVS / PubMed)
if os.path.exists("data/processed/nodoi_round3_links.csv"):
    for t in csv.DictReader(open("data/processed/nodoi_round3_links.csv", encoding="utf-8")):
        if t["pdf_url"]: KNOWN[t["screen_id"]] = t["pdf_url"]
        elif t["landing_url"]: LANDING[t["screen_id"]] = (t["landing_url"], t["landing_type"])
def where(doi, journal):
    p = doi.split("/")[0] if doi else ""
    if not doi: return "Sem DOI: buscar pelo título (link) ou no CNKI/Wanfang se a revista for chinesa"
    return {"10.1016": "Elsevier/ScienceDirect via CAPES", "10.1161": "AHA via CAPES", "10.1523": "J Neurosci (site com verificação; abrir no navegador)",
            "10.1093": "OUP via CAPES", "10.1097": "LWW/Ovid via CAPES", "10.3969": "Revista chinesa: CNKI/Wanfang", "10.3760": "Revista chinesa: CNKI/Wanfang"}.get(p, "Link CAPES; se falhar, buscar pelo título")

def build_rows(ids):
  out = []
  for i, s in enumerate(ids, 1):
    r, a = need[s], smp[need[s]["sample_id"]]
    out.append({"n": i, "prio": strat.get(s, "B"), "save": f"{s}.pdf", "doi": clean(r["doi"]), "title": clean(r["title"]),
                 "author": clean(a["first_author"]), "year": clean(r["year"]), "journal": clean(a["journal"]),
                 "pmid": clean(r["pmid"]), "done": "sim" if s in have else "", "where": where(clean(r["doi"]), clean(a["journal"])), "known": KNOWN.get(s, ""), "landing": LANDING.get(s, ("", ""))})
  return out
rows = build_rows(todo)

# ---- Excel ----------------------------------------------------------------
PROXY = "https://doi-org.ez74.periodicos.capes.gov.br/"  # CAPES EZproxy (CAFe login)
SAVE_PI = "3. Salve o PDF em data/raw/pdfs/ com o nome da coluna 'Salvar como' (ex.: R00012.pdf)."
def write_xlsx(rows, path, heading="Como usar esta planilha", save_line=SAVE_PI):
    wb = Workbook(); ws = wb.active; ws.title = "Para baixar"
    head = ["#", "Prioridade", "Salvar como", "Link CAPES (com acesso)", "DOI", "Título", "Primeiro autor", "Ano", "Periódico", "PMID", "Já baixado", "Onde buscar"]
    ws.append(head)
    fillA, fillB = PatternFill("solid", fgColor="E2EFDA"), PatternFill("solid", fgColor="FFF2CC")
    for x in rows:
        ws.append([x["n"], x["prio"], x["save"], ("abrir via CAPES" if x["doi"] else ("PDF achado (abrir)" if x["known"] else (f"página do artigo ({x['landing'][1]})" if x["landing"][0] else "buscar pelo título"))), x["doi"], x["title"], x["author"], int(x["year"]) if x["year"].isdigit() else x["year"],
                   x["journal"], x["pmid"], x["done"], x["where"]])
        rr = ws.max_row
        for c in range(1, len(head) + 1):
            ws.cell(rr, c).fill = fillA if x["prio"] == "A" else fillB
            ws.cell(rr, c).alignment = Alignment(vertical="top", wrap_text=(c == 6))
        if x["doi"]:
            ws.cell(rr, 4).hyperlink = PROXY + x["doi"]; ws.cell(rr, 4).font = Font(color="0563C1", underline="single", bold=True)
            ws.cell(rr, 5).hyperlink = f"https://doi.org/{x['doi']}"; ws.cell(rr, 5).font = Font(color="0563C1", underline="single")
        else:
            ws.cell(rr, 4).hyperlink = x["known"] or x["landing"][0] or "https://scholar.google.com/scholar?q=" + urllib.parse.quote('"' + x["title"].strip("[]. ") + '"')
            ws.cell(rr, 4).font = Font(color="0563C1", underline="single", bold=True)
        if x["pmid"]:
            ws.cell(rr, 10).hyperlink = f"https://pubmed.ncbi.nlm.nih.gov/{x['pmid']}/"; ws.cell(rr, 10).font = Font(color="0563C1", underline="single")
    for c in range(1, len(head) + 1):
        ws.cell(1, c).font = Font(bold=True, color="FFFFFF"); ws.cell(1, c).fill = PatternFill("solid", fgColor="305496")
    for col, wdt in zip("ABCDEFGHIJKL", (6, 11, 14, 18, 30, 80, 22, 7, 28, 11, 11, 45)):
        ws.column_dimensions[col].width = wdt
    ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:L{ws.max_row}"
    dv = DataValidation(type="list", formula1='"sim,não encontrado"', allow_blank=True); ws.add_data_validation(dv)
    if ws.max_row >= 2: dv.add(f"K2:K{ws.max_row}")  # an empty list has no data rows
    info = wb.create_sheet("Instruções")
    for line in [heading,
                 "1. Comece pelas linhas verdes (prioridade A): o resumo cita volume de infarto ou TTC, maior chance de serem elegíveis.",
                 "2. Entre uma vez na CAFe pelo Portal de Periódicos CAPES no seu navegador; depois clique em 'abrir via CAPES': o artigo abre direto com o acesso da UDESC.",
                 save_line,
                 "4. A coluna 'Já baixado' é atualizada automaticamente quando o PDF está na pasta; marque 'não encontrado' se não existir.",
                 "5. Use o filtro do cabeçalho para ver só A, só pendentes etc.",
                 f"Total: {len(rows)} artigos | prioridade A: {sum(1 for x in rows if x['prio']=='A')} | já baixados: {sum(1 for x in rows if x['done'])}"]:
        info.append([line])
    info.column_dimensions["A"].width = 120; info["A1"].font = Font(bold=True, size=13)
    wb.save(path)


write_xlsx(rows, "data/processed/lista_pdfs_para_baixar.xlsx")

# ---- Markdown (readable as plain text) ------------------------------------
with open("data/processed/lista_pdfs_para_baixar.md", "w", encoding="utf-8") as f:
    f.write(f"# Artigos para baixar\n\nTotal: {len(rows)} | prioridade A: {sum(1 for x in rows if x['prio']=='A')} | "
            f"já baixados: {sum(1 for x in rows if x['done'])}\n\nSalve cada PDF em `data/raw/pdfs/` com o nome indicado. "
            "Comece pela prioridade A. A planilha `lista_pdfs_para_baixar.xlsx` tem o mesmo conteúdo, com filtros.\n")
    for prio, label in (("A", "Prioridade A (o resumo cita volume de infarto/TTC)"), ("B", "Prioridade B")):
        f.write(f"\n---\n\n## {label}\n")
        for x in (y for y in rows if y["prio"] == prio):
            if x["doi"]: link = f"https://doi-org.ez74.periodicos.capes.gov.br/{x['doi']}  (via CAPES)"
            elif x["known"]: link = x["known"] + "  (PDF achado)"
            elif x["landing"][0]: link = x["landing"][0] + f"  (página do artigo, {x['landing'][1]})"
            else: link = "(sem DOI; buscar pelo título" + (f", PubMed {x['pmid']}" if x["pmid"] else "") + ")"
            f.write(f"\n### {x['n']}. {x['save']}{'  ✔ já baixado' if x['done'] else ''}\n\n"
                    f"- **Título:** {x['title']}\n- **Autor:** {x['author']} ({x['year']}), {x['journal']}\n- **Link:** {link}\n- **Onde buscar:** {x['where']}\n")
# ---- HTML (clickable list, opens in any browser or in the app's side panel) --------------------
import html as _h
def link_of(x):
    if x["doi"]: return PROXY + x["doi"], "abrir via CAPES"
    if x["known"]: return x["known"], "PDF achado"
    if x["landing"][0]: return x["landing"][0], f"página do artigo ({x['landing'][1]})"
    return "https://scholar.google.com/scholar?q=" + urllib.parse.quote('"' + x["title"].strip("[]. ") + '"'), "buscar pelo título"
INTRO_PI = "salve o PDF na pasta Downloads (o observador arquiva) ou em data/raw/pdfs com o nome indicado. Entre na CAFe antes de usar os links CAPES. Marque a caixa quando baixar (fica salvo neste navegador)."
def write_html(rows, path, heading="Artigos para baixar", intro=INTRO_PI, key="mcao_dl_done"):
    trs = []
    for x in rows:
        u, lab = link_of(x)
        trs.append(f'<tr data-p="{x["prio"]}" data-w="{_h.escape(x["where"])}" id="{x["save"][:-4]}"><td><input type="checkbox"></td><td>{x["n"]}</td>'
                   f'<td class="p{x["prio"]}">{x["prio"]}</td><td><code>{x["save"]}</code></td><td><a href="{_h.escape(u)}" target="_blank" rel="noopener">{lab}</a></td>'
                   f'<td>{_h.escape(x["title"])}</td><td class="doi">{(f'<span>{_h.escape(x["doi"])}</span> <button class="cp" title="copiar DOI">⧉</button>') if x["doi"] else "—"}</td><td>{_h.escape(x["author"])}</td><td>{x["year"]}</td><td>{_h.escape(x["journal"])}</td><td>{_h.escape(x["where"])}</td></tr>')
    wheres = sorted({x["where"] for x in rows})
    page = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>{_h.escape(heading)} ({len(rows)})</title><style>
    body{{font:14px system-ui,sans-serif;margin:16px;color:#1f2328}} h1{{font-size:20px;margin:0 0 4px}} .bar{{position:sticky;top:0;background:#fff;padding:8px 0;display:flex;gap:8px;flex-wrap:wrap;align-items:center;border-bottom:1px solid #ddd}}
    table{{border-collapse:collapse;width:100%}} th,td{{border-bottom:1px solid #eee;padding:5px 6px;text-align:left;vertical-align:top}} th{{background:#305496;color:#fff;position:sticky;top:46px}}
    .pA{{background:#e2efda;font-weight:600}} .pB{{background:#fff2cc}} tr.done td{{opacity:.45;text-decoration:line-through}} a{{color:#0563c1;font-weight:600;white-space:nowrap}} code{{font-size:12px}}
    input[type=search]{{padding:5px 8px;min-width:260px}} td.doi{{white-space:nowrap;font-family:ui-monospace,Consolas,monospace;font-size:12px}} td.doi span{{user-select:all}} button.cp{{border:1px solid #ccc;background:#f6f8fa;border-radius:4px;cursor:pointer;padding:0 5px}} button.cp.ok{{background:#d1f0d1}} select{{padding:5px}}</style></head><body>
    <h1>{_h.escape(heading)}</h1><div>Total {len(rows)} · prioridade A {sum(1 for x in rows if x['prio']=='A')} · {intro}</div>
    <div class="bar"><input type="search" id="q" placeholder="Filtrar por título, autor, revista, R0..."><select id="p"><option value="">Prioridade: todas</option><option>A</option><option>B</option></select>
    <select id="w"><option value="">Onde buscar: todos</option>{''.join(f'<option>{_h.escape(w)}</option>' for w in wheres)}</select><label><input type="checkbox" id="hide"> ocultar marcados</label><span id="n"></span></div>
    <table><thead><tr><th>✔</th><th>#</th><th>Prio</th><th>Salvar como</th><th>Link</th><th>Título</th><th>DOI</th><th>1º autor</th><th>Ano</th><th>Revista</th><th>Onde buscar</th></tr></thead><tbody>{''.join(trs)}</tbody></table>
    <script>const K='{key}',D=new Set(JSON.parse(localStorage.getItem(K)||'[]')),R=[...document.querySelectorAll('tbody tr')];
    R.forEach(r=>{{const c=r.querySelector('input');c.checked=D.has(r.id);r.classList.toggle('done',c.checked);c.onchange=()=>{{c.checked?D.add(r.id):D.delete(r.id);localStorage.setItem(K,JSON.stringify([...D]));r.classList.toggle('done',c.checked);f()}}}});
    function f(){{const q=document.getElementById('q').value.toLowerCase(),p=document.getElementById('p').value,w=document.getElementById('w').value,h=document.getElementById('hide').checked;let n=0;
    R.forEach(r=>{{const s=(!q||r.innerText.toLowerCase().includes(q))&&(!p||r.dataset.p===p)&&(!w||r.dataset.w===w)&&!(h&&r.classList.contains('done'));r.style.display=s?'':'none';n+=s}});document.getElementById('n').textContent=n+' visíveis'}}
    ['q','p','w','hide'].forEach(i=>document.getElementById(i).addEventListener('input',f));f();
    document.querySelectorAll('button.cp').forEach(b=>b.onclick=()=>{{const t=b.previousElementSibling.textContent;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).catch(()=>{{const r=document.createRange();r.selectNodeContents(b.previousElementSibling);const g=getSelection();g.removeAllRanges();g.addRange(r);document.execCommand('copy')}}).finally(()=>{{b.classList.add('ok');b.textContent='✓';setTimeout(()=>{{b.classList.remove('ok');b.textContent='⧉'}},1200)}})}});</script></body></html>"""
    open(path, "w", encoding="utf-8").write(page)

write_html(rows, "data/processed/lista_pdfs_para_baixar.html")
# full list of what is still missing, for a last rescue attempt: still pending (lists 1-2) + 'not retrieved' (reasonable
# effort exhausted). 'Onde buscar' of the not-retrieved records starts with "[não recuperado]".
nr_ids = [s for s in sorted(not_ret, key=lambda s: (strat.get(s, "B"), s)) if s in need and s not in have and s not in ft_ok and s not in pmc_ok]
rows_all = build_rows(todo + nr_ids)
for x in rows_all:
    if x["save"][:-4] in not_ret: x["where"] = "[não recuperado] " + x["where"]
INTRO_ALL = ("Todos os artigos ainda sem texto completo: os pendentes das listas 1 e 2 e os registrados como 'não recuperado' "
             "(marcados assim na coluna 'Onde buscar'). Salve cada PDF com o nome da coluna 'Salvar como' (ex.: R00012.pdf) na pasta Downloads.")
write_html(rows_all, "data/processed/lista_faltantes_completa.html", heading="Artigos ainda faltantes", intro=INTRO_ALL, key="mcao_dl_done_all")
write_xlsx(rows_all, "data/processed/lista_faltantes_completa.xlsx", heading="Artigos ainda faltantes: como usar esta planilha")
print(f"full missing list: {len(rows_all)} ({len(todo)} pending + {len(nr_ids)} not retrieved)")
print(f"{len(rows)} articles | A {sum(1 for x in rows if x['prio']=='A')} | already downloaded {sum(1 for x in rows if x['done'])}")

# ---- Split among collaborators ---------------------------------------------------------------
# python analysis/22_download_guide.py --split 3   creates the assignment (balanced: dealt in turn after sorting by
# priority, then where-to-search group, then screen ID, so each list gets the same mix of A/B and publishers).
# The assignment is kept in data/processed/split_assignment.csv; every later run refreshes each collaborator's list,
# dropping what has been obtained and dealing any new pending article to the shortest list.
import sys
SPLIT_CSV = "data/processed/split_assignment.csv"
if "--split" in sys.argv:
    k = int(sys.argv[sys.argv.index("--split") + 1])
    order = sorted(rows, key=lambda x: (x["prio"], x["where"], x["save"]))
    with open(SPLIT_CSV, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh); wr.writerow(["screen_id", "list"])
        for i, x in enumerate(order): wr.writerow([x["save"][:-4], i % k + 1])
if os.path.exists(SPLIT_CSV):
    assign = {r["screen_id"]: int(r["list"]) for r in csv.DictReader(open(SPLIT_CSV, encoding="utf-8"))}
    k = max(assign.values())
    for x in rows:  # new pending articles (if any) go to the currently shortest list
        if x["save"][:-4] not in assign:
            sizes = [sum(1 for y in rows if assign.get(y["save"][:-4]) == j) for j in range(1, k + 1)]
            assign[x["save"][:-4]] = sizes.index(min(sizes)) + 1
    with open(SPLIT_CSV, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh); wr.writerow(["screen_id", "list"]); wr.writerows(sorted(assign.items()))
    INTRO_C = ("Entre na CAFe pelo Portal de Periódicos CAPES (com o login da sua instituição) e use o link 'abrir via CAPES'; se não abrir, "
               "copie o DOI (botão ⧉) e abra em https://doi.org. Salve cada PDF com o nome da coluna 'Salvar como' (ex.: R00012.pdf) e envie "
               "os PDFs ao pesquisador responsável. Marque a caixa quando baixar (fica salvo neste navegador).")
    SAVE_C = "3. Salve cada PDF com o nome da coluna 'Salvar como' (ex.: R00012.pdf) e envie os arquivos ao pesquisador responsável."
    os.makedirs("data/processed/listas_colaboradores", exist_ok=True)
    for j in range(1, k + 1):
        part = [dict(x, n=i) for i, x in enumerate((y for y in rows if assign[y["save"][:-4]] == j), 1)]
        base = f"data/processed/listas_colaboradores/lista_{j}"
        write_html(part, base + ".html", heading=f"Lista {j} de {k}: artigos para baixar", intro=INTRO_C, key=f"mcao_dl_done_lista{j}")
        write_xlsx(part, base + ".xlsx", heading=f"Lista {j} de {k}: como usar esta planilha", save_line=SAVE_C)
        print(f"  lista {j}: {len(part)} articles | A {sum(1 for x in part if x['prio']=='A')}")
