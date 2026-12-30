#!/usr/bin/env python3
"""104_docx.py   (phase 8)

A small writer for Word documents, used by the scripts that build the submission package.

This machine has no node, no pandoc and no LibreOffice, so the .docx files are assembled from their
XML parts here. The module covers what the manuscript needs and nothing more: Arial text at a fixed
size, headings, runs that can be bold, italic or superscript, real Word tables, and inline PNG
images sized to the text column while keeping their aspect ratio.

Used by 105_build_stroke_manuscript.py and 106_build_supplement.py.
"""
import os, struct, zipfile
from xml.sax.saxutils import escape

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
NS_DRAW = ('xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
           'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
           'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
           'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')
EMU_PER_IN = 914400


def png_size(path):
    """Width and height in pixels, from the PNG IHDR; no image library on this machine."""
    with open(path, "rb") as f:
        head = f.read(26)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("%s is not a PNG" % path)
    return struct.unpack(">II", head[16:24])


class Docx:
    def __init__(self, font="Arial", size_pt=11, page=(11906, 16838), margin=1134):
        self.font, self.half = font, int(size_pt * 2)
        self.page, self.margin = page, margin
        self.blocks, self.images = [], []     # images: (abs_path, rel_id, part_name)

    # ---- runs and paragraphs ------------------------------------------------
    def _run(self, text, bold=False, italic=False, sup=False, size=None, color=None):
        rpr = "<w:rPr>"
        rpr += '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:cs="%s"/>' % (self.font, self.font, self.font)
        if bold:
            rpr += "<w:b/>"
        if italic:
            rpr += "<w:i/>"
        if sup:
            rpr += '<w:vertAlign w:val="superscript"/>'
        if color:
            rpr += '<w:color w:val="%s"/>' % color
        rpr += '<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (size or self.half, size or self.half)
        rpr += "</w:rPr>"
        return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (rpr, escape(text))

    def _ppr(self, style=None, after=180, before=0, align=None, line=480, keep=False):
        pr = "<w:pPr>"
        if style:
            pr += '<w:pStyle w:val="%s"/>' % style
        if keep:
            pr += "<w:keepNext/>"
        pr += '<w:spacing w:before="%d" w:after="%d" w:line="%d" w:lineRule="auto"/>' % (before, after, line)
        if align:
            pr += '<w:jc w:val="%s"/>' % align
        pr += "</w:pPr>"
        return pr

    def para(self, runs, size=None, **kw):
        """runs: list of (text, {bold, italic, sup, size, color}) or a bare string.

        size, in half-points, is a convenience: it applies to every run that does not set its own.
        It is a run property, so it cannot be passed through to the paragraph properties."""
        if isinstance(runs, str):
            runs = [(runs, {})]
        body = "".join(self._run(t, **dict({"size": size}, **o)) if size else self._run(t, **o)
                       for t, o in runs)
        self.blocks.append("<w:p>%s%s</w:p>" % (self._ppr(**kw), body))

    def heading(self, text, level=1):
        sizes = {1: 28, 2: 24, 3: 22}
        self.blocks.append("<w:p>%s%s</w:p>" % (
            self._ppr(after=120, before=(280 if level == 1 else 220), keep=True),
            self._run(text, bold=True, italic=(level == 3), size=sizes.get(level, 22))))

    def page_break(self):
        self.blocks.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

    # ---- tables -------------------------------------------------------------
    def table(self, rows, widths=None, header=True, size_pt=12):
        """rows: list of list of cell strings. widths in DXA, summing to the text width."""
        ncol = max(len(r) for r in rows)
        total = self.page[0] - 2 * self.margin
        if not widths:
            widths = [total // ncol] * ncol
            widths[-1] = total - sum(widths[:-1])
        half = int(size_pt * 2)
        grid = "".join('<w:gridCol w:w="%d"/>' % w for w in widths)
        out = ['<w:tbl><w:tblPr><w:tblStyle w:val="Tabela"/>'
               '<w:tblW w:w="%d" w:type="dxa"/>'
               # AHA: only horizontal borders above and below the column headings and at the
               # bottom. No vertical rules, no shading, no colour to carry meaning.
               '<w:tblBorders>'
               '<w:top w:val="single" w:sz="8" w:color="000000"/>'
               '<w:bottom w:val="single" w:sz="8" w:color="000000"/>'
               '</w:tblBorders><w:tblLayout w:type="fixed"/></w:tblPr>'
               '<w:tblGrid>%s</w:tblGrid>' % (sum(widths), grid)]
        for i, row in enumerate(rows):
            bold = header and i == 0
            trpr = '<w:trPr><w:cantSplit/>%s</w:trPr>' % ('<w:tblHeader/>' if bold else '')
            under = ('<w:tcBorders><w:bottom w:val="single" w:sz="8" w:color="000000"/>'
                     '</w:tcBorders>') if bold else ''
            cells = ""
            for j in range(ncol):
                txt = row[j] if j < len(row) else ""
                cells += ('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s'
                          '<w:vAlign w:val="center"/></w:tcPr>'
                          '<w:p>%s%s</w:p></w:tc>'
                          % (widths[j], under,
                             self._ppr(after=40, line=240, align=("left" if j == 0 else "right")),
                             self._run(txt, bold=bold, size=half)))
            out.append("<w:tr>%s%s</w:tr>" % (trpr, cells))
        out.append("</w:tbl>")
        self.blocks.append("".join(out))
        # Word needs a paragraph after a table or the next block can merge into it
        self.para("", after=60)

    # ---- images -------------------------------------------------------------
    def image(self, path, max_in=None):
        rid = "rIdImg%d" % (len(self.images) + 1)
        part = "media/image%d.png" % (len(self.images) + 1)
        self.images.append((path, rid, part))
        px_w, px_h = png_size(path)
        text_in = (self.page[0] - 2 * self.margin) / 1440.0
        w_in = min(max_in or text_in, text_in)
        h_in = w_in * px_h / float(px_w)
        max_h = 8.2
        if h_in > max_h:
            w_in *= max_h / h_in
            h_in = max_h
        cx, cy = int(w_in * EMU_PER_IN), int(h_in * EMU_PER_IN)
        n = len(self.images)
        self.blocks.append(
            '<w:p>%s<w:r><w:drawing>'
            '<wp:inline distT="0" distB="0" distL="0" distR="0" %s>'
            '<wp:extent cx="%d" cy="%d"/><wp:docPr id="%d" name="Figura %d"/>'
            '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic><pic:nvPicPr><pic:cNvPr id="%d" name="Figura %d"/><pic:cNvPicPr/></pic:nvPicPr>'
            '<pic:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
            '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
            % (self._ppr(after=80, align="center", keep=True), NS_DRAW, cx, cy, n, n, n, n, rid, cx, cy))

    # ---- output -------------------------------------------------------------
    def save(self, out):
        styles = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:styles %s><w:docDefaults><w:rPrDefault><w:rPr>'
            '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:cs="%s"/><w:sz w:val="%d"/><w:szCs w:val="%d"/>'
            '</w:rPr></w:rPrDefault></w:docDefaults>'
            '<w:style w:type="table" w:styleId="Tabela"><w:name w:val="Table Grid"/></w:style>'
            '</w:styles>' % (W, self.font, self.font, self.font, self.half, self.half))
        document = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document %s %s><w:body>%s'
            '<w:sectPr><w:pgSz w:w="%d" w:h="%d"/>'
            '<w:pgMar w:top="%d" w:right="%d" w:bottom="%d" w:left="%d" w:header="708" w:footer="708"/>'
            '</w:sectPr></w:body></w:document>'
            % (W, NS_DRAW, "".join(self.blocks), self.page[0], self.page[1],
               self.margin, self.margin, self.margin, self.margin))
        rels = ['<Relationship Id="rIdSty" Type="http://schemas.openxmlformats.org/officeDocument/'
                '2006/relationships/styles" Target="styles.xml"/>']
        for _, rid, part in self.images:
            rels.append('<Relationship Id="%s" Type="http://schemas.openxmlformats.org/officeDocument/'
                        '2006/relationships/image" Target="%s"/>' % (rid, part))
        doc_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                    '%s</Relationships>' % "".join(rels))
        ctypes = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                  '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                  '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                  '<Default Extension="xml" ContentType="application/xml"/>'
                  '<Default Extension="png" ContentType="image/png"/>'
                  '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-'
                  'officedocument.wordprocessingml.document.main+xml"/>'
                  '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-'
                  'officedocument.wordprocessingml.styles+xml"/></Types>')
        pkg_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/'
                    '2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("[Content_Types].xml", ctypes)
            z.writestr("_rels/.rels", pkg_rels)
            z.writestr("word/_rels/document.xml.rels", doc_rels)
            z.writestr("word/styles.xml", styles)
            z.writestr("word/document.xml", document)
            for path, _, part in self.images:
                z.write(path, "word/" + part)
        return out
