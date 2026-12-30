#!/usr/bin/env python3
"""108_audit_submission.py   (phase 8)

Audit the submission package in manuscript/stroke/ and report every problem it finds.

The checks are the ones a submission can actually fail on, and the ones a careless build can get
wrong without anyone noticing:

  every number in the text reproduces from the result files; every figure cited is placed, exists
  and is the bare version; every table cited is built; references are contiguous, all cited and all
  used; the abstract is inside the journal's limit; the internal review notes did not leak into the
  package; and each .docx is a readable ZIP whose XML parses.

Exit code 1 if anything fails, so the build cannot be called finished while a check is red.
Run: python analysis/108_audit_submission.py
"""
import csv, io, os, re, sys, zipfile
import xml.dom.minidom as minidom

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STK = os.path.join(ROOT, "manuscript", "stroke")
A = os.path.join(ROOT, "data", "processed", "analysis")
SRC = os.path.join(STK, "manuscrito.md")
ABSTRACT_LIMIT = 300        # ahajournals.org/str, verified 2026-12-29

fails, warns = [], []


def fail(area, msg):
    fails.append((area, msg))


def warn(area, msg):
    warns.append((area, msg))


def rows(name, **where):
    return [r for r in csv.DictReader(io.open(os.path.join(A, name), encoding="utf-8"))
            if all(r.get(k) == v for k, v in where.items())]


def br(x, nd=3):
    return ("%.*f" % (nd, float(x))).replace(".", ",")


text = io.open(SRC, encoding="utf-8").read()
body = text[text.index("<<H1>>Introdu"):] if "<<H1>>Introdu" in text else text

# ---------------------------------------------------------------- 1. numbers
cv = rows("meta_cv_results.csv", scenario="as_reported",
          analysis="primary (published numbers)", stratum="ALL (all units)")[0]
checks = [
    (br(cv["est"]), "CV agrupado"), (br(cv["ci_lo"]), "IC inferior"), (br(cv["ci_hi"]), "IC superior"),
    (br(cv["pi_lo"]), "predição inferior"), (br(cv["pi_hi"]), "predição superior"),
]
for val, lab in checks:
    if val not in text:
        fail("números", "%s (%s) não aparece no texto" % (lab, val))
if cv["groups"] != "611" or cv["studies"] != "375":
    fail("números", "k/estudos do conjunto principal mudaram: %s/%s" % (cv["groups"], cv["studies"]))

rob = {(r["moderator"], r["term"]): r for r in rows("metareg_rob.csv", scenario="as_reported")}
for key, lab in ((("n_low_risk_domains", "lowdom"), "domínios de baixo risco"),
                 (("syrcle_blinding_outcome_assessment", ".xlow"), "cegamento do desfecho"),
                 (("camarades_continuous", "cam_c"), "escore CAMARADES")):
    v = br(rob[key]["ratio"])
    if v not in text:
        fail("números", "%s (%s) não aparece no texto" % (lab, v))

fv = [r for r in csv.DictReader(io.open(os.path.join(A, "fig_variance.csv"), encoding="utf-8"))
      if r["level"] == "all units"][0]
for pct, lab in ((round(float(fv["pct_between_studies"])), "entre estudos"),
                 (round(float(fv["pct_within_study"])), "entre grupos")):
    if ("%d%%" % pct) not in text and ("%d por cento" % pct) not in text:
        warn("números", "a repartição da variância %s (%d%%) não aparece literalmente" % (lab, pct))

ss = [r for r in rows("sample_size_tables.csv", scenario="as_reported")
      if r["stratum"] == "ALL (all units)" and r["reduction"] == "0.3" and r["power"] == "0.8"][0]
for v, lab in ((ss["n_pooled"], "n com CV agrupado"), (ss["n_worst"], "n no pior caso")):
    if v not in text:
        fail("números", "%s (%s) não aparece no texto" % (lab, v))

# ---------------------------------------------------------------- 2. figures
cited_fig = re.findall(r"<<FIG:([A-Za-z0-9_]+)>>", text)
if len(cited_fig) != len(set(cited_fig)):
    fail("figuras", "figura colocada mais de uma vez")
for key in cited_fig + ["Figure_S1", "Figure_S2", "Figure_S3"]:
    if not os.path.exists(os.path.join(ROOT, "figures", "submission", key + ".png")):
        fail("figuras", "%s não existe em figures/submission/" % key)
    if not os.path.exists(os.path.join(STK, "figuras", key + ".png")):
        fail("figuras", "%s.png ausente da pasta de entrega" % key)
# every figure and panel the prose names must exist, and every figure placed must be cited
panels = set(re.findall(r"Figura (\d+)([A-F])?", body))
for n, _ in panels:
    if int(n) > len(cited_fig):
        fail("figuras", "o texto cita a Figura %s, e só %d figuras são colocadas" % (n, len(cited_fig)))
for n in range(1, len(cited_fig) + 1):
    if not re.search(r"Figura %d[A-F]?\b" % n, body):
        warn("figuras", "a Figura %d é colocada mas nunca citada no texto" % n)
# the panels cited must be the ones the legend describes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib.machinery import SourceFileLoader as _SFL
_man = _SFL("man0", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "105_build_stroke_manuscript.py")).load_module()
for fignum, key in enumerate(cited_fig, 1):
    leg = _man.FIGLEG[key][1]
    described = set(re.findall(r"<B>([A-F])</B>", leg))
    cited = {ltr for n, ltr in panels if n == str(fignum) and ltr}
    if cited - described:
        fail("figuras", "o texto cita painéis %s da Figura %d que a legenda não descreve"
             % (sorted(cited - described), fignum))
    if described - cited:
        warn("figuras", "a legenda da Figura %d descreve painéis %s que o texto não cita"
             % (fignum, sorted(described - cited)))

# ---------------------------------------------------------------- 3. tables
placed = re.findall(r"<<TABLE:(\d+)>>", text)
for n in placed:
    if not re.search(r"Tabela %s\b" % n, body):
        warn("tabelas", "a Tabela %s é colocada mas nunca citada" % n)
for m in re.finditer(r"Tabela (\d+)", body):
    if m.group(1) not in placed:
        fail("tabelas", "o texto cita a Tabela %s, que não é colocada" % m.group(1))

# ---------------------------------------------------------------- 4. references
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib.machinery import SourceFileLoader
man = SourceFileLoader("man", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                           "105_build_stroke_manuscript.py")).load_module()
cites, seen = re.findall(r"\^([\d,]+)\^", text), []
for grp in cites:
    for o in grp.split(","):
        if int(o) not in seen:
            seen.append(int(o))
for o in seen:
    if o not in man.REFS:
        fail("referências", "a referência %d é citada e não existe" % o)
for o in man.REFS:
    if o not in seen:
        fail("referências", "a referência %d existe e nunca é citada" % o)
for n, r in man.REFS.items():
    if "doi:" not in r:
        warn("referências", "a referência %d não traz DOI" % n)

# ---------------------------------------------------------------- 5. abstract
abs_txt = text[text.index("<<H1>>Resumo"):text.index("<<H1>>Abreviaturas")]
abs_words = len(re.sub(r"<<[^>]+>>|\^[\d,]+\^", " ", abs_txt).split())
if abs_words > ABSTRACT_LIMIT:
    fail("resumo", "%d palavras, acima do limite de %d" % (abs_words, ABSTRACT_LIMIT))

# ---------------------------------------------------------------- 6. leaks
for name in os.listdir(STK):
    p = os.path.join(STK, name)
    # ~$ files are Word's own lock files; LEIA-ME.md is the note to the PI and is meant to say what
    # still needs checking, so it is not a submission file and not scanned for leaks.
    if not os.path.isfile(p) or name.startswith("~$") or name == "LEIA-ME.md":
        continue
    if name.endswith(".docx"):
        try:
            z = zipfile.ZipFile(p)
            xml = z.read("word/document.xml").decode("utf-8")
            minidom.parseString(xml)
        except Exception as e:
            fail("docx", "%s não abre ou não é XML válido (%s)" % (name, e))
            continue
        plain = re.sub(r"<[^>]+>", "", xml)
    else:
        plain = io.open(p, encoding="utf-8", errors="replace").read()
    for needle in ("Notas para a revis", "fora do texto", "julgamento meu", "a conferir",
                   "A completar pelo autor", "A confirmar pelo autor"):
        if needle in plain:
            (warn if "pelo autor" in needle else fail)(
                "vazamento", "%s contém \u201c%s\u201d" % (name, needle))

# ---------------------------------------------------------------- 7. AI tells
for m in re.finditer(r"[^\s]\u2014[^\s]|\s\u2014\s", body):
    fail("estilo", "travessão usado como conectivo: \u201c%s\u201d" % body[max(0, m.start()-30):m.end()+30].replace("\n", " "))
# Short lines are a tell of chopped-up AI prose, except in the lists the AHA asks for by name.
listas = ("Métodos suplementares", "Tabelas S1", "Figuras S1")
paras = [x for x in body.split("\n")
         if x and not x.startswith("<<") and not x.startswith("#")
         and not x.startswith(listas)]
short = [x for x in paras if len(x.split()) < 12]
if short:
    warn("estilo", "%d parágrafos curtos: %s" % (len(short), [x[:40] for x in short]))

# ---------------------------------------------------------------- 7b. AHA structure
ordem = [m.group(1) for m in re.finditer(r"<<H1>>(.+)", text)]
esperada = ["Resumo", "Abreviaturas não padronizadas", "Introdução", "Métodos", "Resultados",
            "Discussão", "Agradecimentos", "Fontes de financiamento", "Conflitos de interesse",
            "Disponibilidade de dados e código", "Material suplementar", "Referências",
            "Tabelas", "Figuras e legendas"]
if ordem != esperada:
    fail("estrutura", "a ordem das seções não é a do guia da AHA: %s" % ordem)
if "<<RUNNING>>" not in text:
    fail("estrutura", "falta o título resumido na folha de rosto")
else:
    curto = text.split("<<RUNNING>>")[1].split("\n")[0].strip()
    if len(curto) > 50:
        fail("estrutura", "título resumido com %d caracteres, acima de 50" % len(curto))
# The journal is American, so the English documents keep American spelling. Data keys are
# exempt: a CSV column name spells itself however the data file spells it.
_BRIT = ("colour", "behaviour", "favour", "labour", "centre", "fibre", "grey", "whilst",
         "amongst", "programme", "ageing", "judgement", "modelling", "labelled", "levelled",
         "digitised", "randomised", "standardised", "summarised", "categorised", "normalised",
         "minimised", "utilised", "recognised", "organised", "haemorrhage", "oedema",
         "anaemia", "ischaemia", "ischaemic")
for _src in ("106_build_supplement.py", "107_build_legends_stroke.py"):
    _fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), _src)
    if not os.path.exists(_fp):
        continue
    _code = io.open(_fp, encoding="utf-8").read()
    # strip the CSV-key lookups, whose spelling belongs to the data file
    _prose = re.sub(r'r\["[^"]+"\]', "", _code)
    for _w in _BRIT:
        if re.search(r"\b%s\b" % _w, _prose, re.I):
            fail("grafia", "%s usa a grafia britanica \"%s\"" % (_src, _w))

# Limits the journal sets for Original Contributions, the article type its guide assigns to
# systematic reviews and meta-analyses. The body count is read back from the built document,
# so the audit checks the number the journal will actually see on the title page.
_doc = os.path.join(STK, "Manuscrito_Stroke.docx")
if os.path.exists(_doc):
    _xml = re.sub(r"<[^>]+>", "", zipfile.ZipFile(_doc).read("word/document.xml").decode("utf-8"))
    _m = re.search(r"Texto principal: ([\d.]+) palavras", _xml)
    if not _m:
        fail("limites", "a folha de rosto nao declara a contagem do texto principal")
    else:
        _corpo = int(_m.group(1).replace(".", ""))
        if _corpo > 5000:
            fail("limites", "texto principal com %d palavras, acima das 5.000 da categoria" % _corpo)
if len(man.REFS) > 50:
    fail("limites", "%d referencias, acima do maximo de 50" % len(man.REFS))
_itens = len(cited_fig) + len(placed)
if _itens > 8:
    fail("limites", "%d figuras e tabelas somadas, acima do maximo de 8" % _itens)

if "<<TOTALCOUNT>>" not in text:
    fail("estrutura", "a folha de rosto não traz a contagem total do manuscrito")
if "teve acesso integral a todos os dados" not in text:
    fail("estrutura", "falta a declaração de acesso aos dados que a AHA exige")
if "<<H2>>Análise estatística" not in text:
    fail("estrutura", "falta a subseção de análise estatística nos métodos")
if "<<H2>>Uso de ferramentas automatizadas" not in text:
    fail("estrutura", "falta a subseção sobre uso de ferramentas automatizadas")
if re.search(r"\^[\d,]+\^", abs_txt):
    fail("resumo", "o resumo cita referências, que a AHA não permite")
for n, r in man.REFS.items():
    autores = r.split(". ")[0]
    if "et al" in autores and autores.count(",") < 9:
        fail("referências", "a referência %d usa et al. antes de dez autores" % n)

# ---------------------------------------------------------------- 7c. AHA formatting
# 12 point, double spaced, 1 inch margins, and no table wider than the text column.
for name in ("Manuscrito_Stroke.docx", "Material_Suplementar.docx", "Figure_and_Table_Legends.docx"):
    fp = os.path.join(STK, name)
    if not os.path.exists(fp):
        continue
    xml = zipfile.ZipFile(fp).read("word/document.xml").decode("utf-8")
    sty = zipfile.ZipFile(fp).read("word/styles.xml").decode("utf-8")
    if 'w:sz w:val="24"' not in sty:
        fail("formato", "%s não usa 12 pontos como tamanho padrão" % name)
    m = re.search(r'<w:pgMar w:top="(\d+)" w:right="(\d+)" w:bottom="(\d+)" w:left="(\d+)"', xml)
    if not m or any(int(x) != 1440 for x in m.groups()):
        fail("formato", "%s não tem margens de uma polegada" % name)
    # Table cells stay single-spaced on purpose, so only paragraphs outside tables are checked.
    outside = re.sub(r"<w:tbl>.*?</w:tbl>", "", xml, flags=re.S)
    lines = re.findall(r'<w:spacing w:before="\\d+" w:after="\\d+" w:line="(\\d+)"', outside)
    if lines and lines.count("480") < 0.9 * len(lines):
        fail("formato", "%s tem %d de %d paragrafos fora de tabela sem espaco duplo"
             % (name, len(lines) - lines.count("480"), len(lines)))
    page = re.search(r'<w:pgSz w:w="(\d+)"', xml)
    text_w = int(page.group(1)) - 2 * 1440 if page else 0
    for grid in re.findall(r"<w:tblGrid>(.*?)</w:tblGrid>", xml):
        total = sum(int(x) for x in re.findall(r'<w:gridCol w:w="(\d+)"/>', grid))
        if total > text_w:
            fail("formato", "%s tem tabela de %d twips numa coluna de texto de %d"
                 % (name, total, text_w))

# ---------------------------------------------------------------- 8. package
for required in ("Manuscrito_Stroke.docx", "Material_Suplementar.docx",
                 "Figure_and_Table_Legends.docx", "figuras"):
    if not os.path.exists(os.path.join(STK, required)):
        fail("pacote", "%s ausente de manuscript/stroke/" % required)

print("AUDITORIA DO PACOTE DE SUBMISSÃO")
print("  figuras colocadas: %d | tabelas: %d | referências: %d | resumo: %d palavras"
      % (len(cited_fig), len(placed), len(man.REFS), abs_words))
print()
if fails:
    print("FALHAS (%d)" % len(fails))
    for a, m in fails:
        print("  [%s] %s" % (a, m))
else:
    print("FALHAS: nenhuma")
print()
if warns:
    print("AVISOS (%d)" % len(warns))
    for a, m in warns:
        print("  [%s] %s" % (a, m))
else:
    print("AVISOS: nenhum")
sys.exit(1 if fails else 0)
