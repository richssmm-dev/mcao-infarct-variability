#!/usr/bin/env python3
"""103_build_legends_docx.py   (phase 8)

Write manuscript/legendas_figuras_tabelas.docx, the figure and table legends.

A .docx is a ZIP of XML parts, and this machine has no node, no pandoc and no LibreOffice, so the
file is assembled here from the four parts Word needs. Nothing exotic is used: one styles part, one
document part, and runs that are either bold (the label) or plain (the legend).

The legends carry what the figures used to print inside the image. The submission figures are drawn
without title, subtitle or caption (FIG_BARE=1 in 62_figures.R and 76_prisma_figure.R), because the
journal puts that text here instead. They also carry the limits the figure audit of 2026-12-29 found,
so that a reader is told which panels hide points above their axis, which variance component sits at
the model's boundary, and which slope is an average over units that differ.

Output: manuscript/legendas_figuras_tabelas.docx
Run: python analysis/103_build_legends_docx.py
"""
import io, os, zipfile
from xml.sax.saxutils import escape

OUT = os.path.join("manuscript", "legendas_figuras_tabelas.docx")
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'

FIGURAS = [
 ("Figura 1.",
  "Fluxo dos registros (PRISMA 2020). A triagem foi feita sobre amostra aleatória estratificada por ano, "
  "e um desenho em duas fases deixou parte dos textos completos deliberadamente não procurada. Caixas "
  "sólidas: registros que saem do fluxo; caixa tracejada: o único conjunto que entra nele, usado apenas em "
  "sensibilidade. As três últimas caixas contam grupos controle, não estudos."),
 ("Figura 2.",
  "Coeficiente de variação agrupado por categoria de unidade, cenário as_reported. Ponto: estimativa "
  "agrupada. Barra escura: IC 95%. Barra clara: intervalo de predição de 95%, que é a faixa aplicável a um "
  "laboratório novo."),
 ("Figura 3.",
  "Distribuição do coeficiente de variação nos 611 grupos controle da análise principal. Linha tracejada: "
  "mediana. Nenhum modelo está envolvido; é a dispersão bruta que o intervalo de predição da Figura 2 "
  "resume."),
 ("Figura 4.",
  "Animais por grupo para 80% de poder, em função do coeficiente de variação do grupo controle, para "
  "reduções de 20%, 30% e 50% do volume de infarto (t não central exata, alfa bilateral 0,05). Área cinza: "
  "densidade dos 611 coeficientes observados. Faixa rosa: tamanhos de grupo de uso corrente. As curvas "
  "continuam acima do eixo."),
 ("Figura 5.",
  "Coeficiente de variação por duração da oclusão. Caixas: mediana e intervalo interquartil; pontos: "
  "grupos individuais; números em vermelho: medianas. Sete grupos acima de 100% ficam fora do eixo mas "
  "entram em todas as estatísticas. A faixa de referência reúne tudo acima de 90 minutos."),
 ("Figura 6.",
  "Acima: coeficiente de variação por ano, com reta de mínimos quadrados para exibição; a estimativa do "
  "modelo é queda de 2,1% ao ano (0,979; IC 95% 0,968 a 0,990; 523 grupos). Abaixo: proporção de estudos "
  "que relatam cada item de rigor, por ano."),
 ("Figura 7.",
  "Coeficiente de variação relatado contra a imprecisão da sua estimativa, 1 sobre a raiz de (n \u2212 1), "
  "com o eixo invertido. Linha: regressão de Egger multinível (\u22121,547; IC 95% \u22122,135 a \u22120,959; "
  "p = 3,3 \u00d7 10\u207b\u2077). As faixas horizontais decorrem de n ser discreto."),
 ("Figura 8.",
  "Risco de viés pelos dez domínios SYRCLE. \u201cNão descrito\u201d é julgado incerto e nunca baixo risco, "
  "de modo que a faixa cinza mede o que não se relata."),
 ("Figura 9.",
  "Poder para detectar uma redução de 30%, calculado com o n de cada grupo contra o coeficiente de "
  "variação agrupado. O poder depende então só do tamanho do grupo, e cada barra é um tamanho de grupo: os "
  "intervalos vazios são consequência disso, não de dados faltantes. Linha tracejada: 80%, alcançado por "
  "27,0% dos grupos."),
 ("Figura 10.",
  "Desvio-padrão contra média do volume de infarto, em escala logarítmica, por unidade (lei de Taylor). "
  "Linha contínua: ajuste multinível agrupado, inclinação 0,87 (IC 95% 0,81 a 0,92). Linha tracejada: "
  "inclinação 1, que seria coeficiente de variação constante. A inclinação agrupada média unidades de "
  "escala diferente; dentro de cada uma ela vai de 0,55 a 1,03."),
 ("Figura 11.",
  "Variância do ln(CV) por unidade, repartida entre estudos, entre grupos do mesmo estudo e erro amostral. "
  "O asterisco marca um componente entre estudos estimado em zero, que é o modelo no seu limite com poucos "
  "estudos."),
 ("Figura 12.",
  "Volume médio de infarto contra tamanho do estudo, nos grupos controle relatados em mm\u00b3."),
 ("Figura 13.",
  "Mediana do coeficiente de variação por unidade, duração da oclusão e espécie. Cada célula traz a "
  "mediana e, entre parênteses, o número de grupos. Células com menos de cinco grupos foram omitidas."),
 ("Figura S1.",
  "Validação da digitalização contra o valor publicado, nos grupos cujo valor aparece em número e em "
  "figura. Diferença percentual contra a média dos dois valores, em escala logarítmica. Linhas tracejadas: "
  "percentis 2,5 e 97,5, não limites de concordância. A acurácia é quase bimodal: a maioria dentro de 5% e "
  "uma minoria além de 20%."),
 ("Figura S2.",
  "Coeficiente de variação segundo o que o estudo relata sobre mortalidade e exclusões. Caixas: mediana e "
  "intervalo interquartil; pontos: grupos individuais. Estudos que não relatam nenhuma das duas aparentam "
  "menor variabilidade (0,784; IC 95% 0,641 a 0,959; p = 0,018)."),
]

TABELAS = [
 ("Tabela 1.",
  "Coeficiente de variação agrupado por categoria de unidade, cenário as_reported: grupos, estudos, "
  "estimativa com IC 95%, intervalo de predição de 95% e I\u00b2 multinível. Só recebem estimativa "
  "agrupada os estratos com pelo menos 10 grupos de 5 estudos."),
 ("Tabela 2.",
  "Associação entre condução do estudo e variabilidade relatada, 611 grupos de 375 estudos, cenário "
  "as_reported. Razões acima de 1 indicam maior variabilidade relatada. As categorias são desiguais: a "
  "comparação entre alto risco e incerto no cegamento repousa sobre dois grupos."),
 ("Tabela 3.",
  "Moderadores do coeficiente de variação, cenário as_reported, 611 grupos de 375 estudos. Cada moderador "
  "foi testado isoladamente; a coluna p é o teste omnibus e as razões são lidas contra a categoria de "
  "referência entre parênteses. A tabela completa está no suplemento."),
 ("Tabela 4.",
  "Animais por grupo para detectar uma redução relativa do volume de infarto (alfa bilateral 0,05, t não "
  "central exata). A primeira coluna usa o CV agrupado de 0,217; a segunda, o limite superior do intervalo "
  "de predição, 0,839. Supõem desvios-padrão iguais nos dois braços e são, por isso, conservadores."),
 ("Tabela 5.",
  "Análises de sensibilidade, cenário as_reported, com a estimativa principal para comparação. Oito são "
  "pré-especificadas e duas, assinaladas, são post hoc."),
]

NOTA = ("Onde um eixo termina antes do maior valor observado, a figura recorta apenas a vista: nenhum "
        "ponto é retirado antes de calcular medianas, quartis, retas de regressão ou densidades, e o "
        "painel declara quantos grupos ficam fora do eixo. Sete grupos têm coeficiente de variação acima "
        "de 1,0, o maior deles 1,66.")


def para(runs, style=None, after=200, justify=True):
    pr = "<w:pPr>"
    if style:
        pr += '<w:pStyle w:val="%s"/>' % style
    pr += '<w:spacing w:after="%d" w:line="300" w:lineRule="auto"/>' % after
    if justify:
        pr += '<w:jc w:val="both"/>'
    pr += "</w:pPr>"
    body = ""
    for text, bold, italic, small in runs:
        rpr = "<w:rPr>"
        if bold:
            rpr += "<w:b/>"
        if italic:
            rpr += "<w:i/>"
        if small:
            rpr += '<w:sz w:val="19"/><w:color w:val="444444"/>'
        rpr += "</w:rPr>"
        body += '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (rpr, escape(text))
    return "<w:p>%s%s</w:p>" % (pr, body)


def legend(label, text):
    return para([(label, True, False, False), (" " + text, False, False, False)], after=220)


blocks = [
    para([("Legendas de figuras e tabelas", True, False, False)], style="Titulo", after=80, justify=False),
    para([("Variabilidade do volume de infarto em grupos controle de MCAO em roedores: "
           "revisão sistemática e metanálise", False, True, False)], after=160, justify=False),
    para([("As figuras são entregues sem título, subtítulo ou rodapé dentro da imagem; tudo o que elas "
           "diziam está aqui. Os arquivos de submissão estão em figures/submission/, em PNG e PDF.",
           False, False, True)], after=320, justify=False),
    para([("Figuras", True, False, False)], style="Cabecalho1", after=160, justify=False),
]
blocks += [legend(a, b) for a, b in FIGURAS]
blocks.append(para([("Tabelas", True, False, False)], style="Cabecalho1", after=160, justify=False))
blocks += [legend(a, b) for a, b in TABELAS]
blocks.append(para([("Nota sobre os eixos", True, False, False)], style="Cabecalho1", after=160, justify=False))
blocks.append(para([(NOTA, False, False, False)], after=200))

document = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:document %s><w:body>%s'
    '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
    '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="708" w:footer="708"/>'
    '</w:sectPr></w:body></w:document>' % (W, "".join(blocks))
)

styles = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:styles %s>'
    '<w:docDefaults><w:rPrDefault><w:rPr>'
    '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/><w:sz w:val="22"/>'
    '</w:rPr></w:rPrDefault></w:docDefaults>'
    '<w:style w:type="paragraph" w:styleId="Titulo"><w:name w:val="Title"/>'
    '<w:pPr><w:spacing w:before="0" w:after="80"/><w:keepNext/></w:pPr>'
    '<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/><w:sz w:val="34"/></w:rPr></w:style>'
    '<w:style w:type="paragraph" w:styleId="Cabecalho1"><w:name w:val="heading 1"/>'
    '<w:pPr><w:outlineLvl w:val="0"/><w:spacing w:before="320" w:after="160"/><w:keepNext/></w:pPr>'
    '<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/><w:sz w:val="26"/></w:rPr></w:style>'
    '</w:styles>' % W
)

content_types = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
    '</Types>'
)

rels = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
    '</Relationships>'
)

doc_rels = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
    '</Relationships>'
)

os.makedirs("manuscript", exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", content_types)
    z.writestr("_rels/.rels", rels)
    z.writestr("word/_rels/document.xml.rels", doc_rels)
    z.writestr("word/styles.xml", styles)
    z.writestr("word/document.xml", document)

print("escrito: %s  (%d legendas de figura, %d de tabela, %.1f KB)"
      % (OUT, len(FIGURAS), len(TABELAS), os.path.getsize(OUT) / 1024))
