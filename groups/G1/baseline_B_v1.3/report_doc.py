"""report_doc.py : the draft report of Baseline B, in Word

T. Santos, L. Batista · Ship and Ocean Systems Design 2026 · Baseline B (group 1)

    python report_doc.py      results/Baseline_B_draft_report.docx, from baseline_B.json and results/ (a few seconds)
                              report.py calls it at its end. It needs python-docx: pip install python-docx

A Word file that the group edits and hands in: the order of the scope sheet of group 1 (Rev. 1), D1 to D10, with one
heading per STU item. Under each item: the method in one line with its references, the table or figure of the run,
short sentences that state the results, and a gap in brackets for what the group writes (the discussion, and what the
program does not give yet). Then the references and, in Appendix A, every input with its tag and source.
Nothing here computes the ship: every number is read from baseline_B.json (checked by baseline.load) or from the files
report.py wrote in results/, so the report, the files and the frozen Baseline always agree.
"""
import csv
import json
import os
import re
from xml.sax.saxutils import escape

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

from baseline import JSON_FILE, load
from report import OUT, VERSION

DOCX = os.path.join(OUT, "Baseline_B_draft_report.docx")
BLUE, INK, GREY = RGBColor(0x1F, 0x4E, 0x79), RGBColor(0x19, 0x19, 0x19), RGBColor(0x66, 0x66, 0x66)
GAP_INK, GAP_FILL, HEAD_FILL, RULE = RGBColor(0xA8, 0x47, 0x14), "FDF1E7", "E8EEF4", "BFBFBF"
WIDTH = 16.0                                     # cm of text: A4 with margins of 2.5 cm
BODY, CODE = "Calibri", "Consolas"

REFERENCES = [
    "Biran, A. and López-Pulido, R. (2014). Ship Hydrostatics and Stability, 2nd ed. Oxford: Butterworth-Heinemann.",
    "Brix, J. (ed.) (1993). Manoeuvring Technical Manual. Hamburg: Seehafen Verlag.",
    "Buxton, I.L. (1976). Engineering Economics and Ship Design, 2nd ed. Wallsend: British Ship Research Association.",
    "DNV (2025). Rules for Classification of Ships, Part 6 Chapter 2 Section 1: Battery power. Høvik: DNV. "
    "[Check the edition.]",
    "European Union (2023a). Directive (EU) 2023/959 amending Directive 2003/87/EC (EU Emissions Trading System, "
    "maritime transport). Official Journal L 130.",
    "European Union (2023b). Regulation (EU) 2023/1805 on the use of renewable and low-carbon fuels in maritime "
    "transport (FuelEU Maritime). Official Journal L 234.",
    "Holtrop, J. (1984). A statistical re-analysis of resistance and propulsion data. International Shipbuilding "
    "Progress, 31(363), 272–276.",
    "Holtrop, J. and Mennen, G.G.J. (1982). An approximate power prediction method. International Shipbuilding "
    "Progress, 29(335), 166–170.",
    "IEC (2022). IEC 62619: Secondary cells and batteries containing alkaline or other non-acid electrolytes. "
    "Safety requirements for secondary lithium cells and batteries, for use in industrial applications.",
    "IMO (1966). International Convention on Load Lines, 1966, as modified by the Protocol of 1988 (ICLL).",
    "IMO (1969). International Convention on Tonnage Measurement of Ships, 1969 (ITC 69).",
    "IMO (2008). International Code on Intact Stability, 2008 (IS Code), resolution MSC.267(85).",
    "IMO (2021). MARPOL Annex VI, Chapter 4, Regulations 19, 24 and 28 (EEDI and CII), as amended.",
    "IMO (2026). Amendments to MARPOL Annex VI: the North-East Atlantic Emission Control Area, resolution "
    "MEPC.407(84).",
    "ISO (1985). ISO 5807:1985, Documentation symbols and conventions for data, program and system flowcharts. "
    "Geneva: International Organization for Standardization.",
    "Keller, J. auf'm (1966). Enige aspecten bij het ontwerpen van scheepsschroeven. Schip en Werf, 33(24).",
    "Klein Woud, H. and Stapersma, D. (2002). Design of Propulsion and Electric Power Generation Systems. London: "
    "IMarEST.",
    "Lackenby, H. (1950). On the systematic geometrical variation of ship forms. Transactions of the Institution of "
    "Naval Architects, 92, 289–316.",
    "Papanikolaou, A. (2026). Ship Design: Methodologies of Preliminary Design. Springer.",
    "Schneekluth, H. and Bertram, V. (1998). Ship Design for Efficiency and Economy, 2nd ed. Oxford: "
    "Butterworth-Heinemann.",
    "Tupper, E.C. (2013). Introduction to Naval Architecture, 5th ed. Oxford: Butterworth-Heinemann.",
    "Watson, D.G.M. (1998). Practical Ship Design. Oxford: Elsevier.",
]


# labels of the result files as they read in a report (the files keep the program's short names)
PRETTY = {"RT": "R_T", "PE": "P_E", "PB calm": "P_B, calm water", "w": "wake fraction w", "t": "thrust deduction t",
          "friction x (1+k1)": "friction × (1 + k_1)", "wave": "wave making", "AE/A0": "A_E/A_0", "BML": "BM_L [m]",
          "LCF": "LCF [% L, + fwd]", "MCT": "MCT 1 cm [t m]", "TPC": "TPC [t/cm]", "eta_0": "η_0",
          "w (twin screw)": "wake fraction w (twin screw)", "t (twin screw)": "thrust deduction t (twin screw)",
          "PB calm, both units": "P_B, calm water, both units"}


# ==== NUMBERS AND TEXT ================================================================================================
def num(v, d=None):
    """A number as a report prints it: thousands separated, decimals by size, a true minus sign."""
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, int):
        return f"{v:,}".replace("-", "−")
    if isinstance(v, float):
        if d is None:
            a = abs(v)
            d = 0 if a >= 1000 else 1 if a >= 100 else 2 if a >= 1 else 3
        return f"{v:,.{d}f}".replace("-", "−")
    return "–" if v is None or v == "" else str(v)


def label(s):
    return PRETTY.get(s, s).replace("eta_", "η_")


UNITS = {"m3": "m³", "-": "", "EUR": "€", "EUR/TEU": "€/TEU", "g CO2/t nm": "g CO₂/(t nm)"}


def unit(u):
    return UNITS.get(u, u)


SUB = re.compile(r"(?<=[A-Za-zη])_(\{[^}]*\}|[A-Za-z0-9]+)")


def runs(p, text, rich=True, size=None, bold=False, italic=False, color=None, font=None):
    """Text into the paragraph p; with rich, X_ab becomes X with ab as a subscript."""
    parts, k = [], 0
    if rich:
        for m in SUB.finditer(text):
            parts += [(text[k:m.start()], False), (m.group(1).strip("{}"), True)]
            k = m.end()
    parts.append((text[k:], False))
    for t, sub in parts:
        if t:
            r = p.add_run(t)
            r.font.subscript = sub or None
            r.bold, r.italic = bold or None, italic or None
            if size:
                r.font.size = Pt(size)
            if color is not None:
                r.font.color.rgb = color
            if font:
                r.font.name = font


def read_csv(name):
    """A file of results/ as (header, rows), numbers as numbers."""
    def conv(v):
        if v in ("True", "False"):
            return v == "True"
        for f in (int, float):
            try:
                return f(v)
            except ValueError:
                pass
        return v
    with open(os.path.join(OUT, name), newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    return rows[0], [[conv(v) for v in r] for r in rows[1:]]


def quantities(name):
    """A quantity-value-unit file of results/ as {quantity: (value, unit)}."""
    return {q: (v, u) for q, v, u in read_csv(name)[1]}


# ==== EQUATIONS: a small LaTeX-like text to Word's math (OMML) ========================================================
TOK = re.compile(r"\\[A-Za-z]+|[A-Za-z]+|\d+(?:\.\d+)?|\s+|.")
FUNCS = {"sin", "cos", "tan", "log", "ln", "exp", "min", "max"}


STARMATH = {"GT", "LT", "GE", "LE", "IN", "OR", "AND", "NOT", "OVER", "SUM", "PROD", "INT", "LIM"}


def _r(text, upright):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if upright else ""
    if text.upper() in STARMATH:                           # a word joiner, or LibreOffice reads GT as "greater than"
        text = text[0] + "\u2060" + text[1:]
    return f'<m:r>{sty}<m:t xml:space="preserve">{escape(text)}</m:t></m:r>'


def _arg(tk, i, up):
    while tk[i].isspace():
        i += 1
    return _seq(tk, i + 1, up, "}") if tk[i] == "{" else _atom(tk, i, up)


def _atom(tk, i, up):
    t = tk[i]
    if t == "\\frac":
        a, i = _arg(tk, i + 1, up)
        b, i = _arg(tk, i, up)
        return f"<m:f><m:num>{a}</m:num><m:den>{b}</m:den></m:f>", i
    if t == "\\sqrt":
        a, i = _arg(tk, i + 1, up)
        return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{a}</m:e></m:rad>', i
    if t == "\\text":                                      # \text{words}: upright, spaces kept
        j = tk.index("}", i)
        return _r("".join(tk[i + 2:j]), True), j + 1
    if t == "\\quad":
        return _r("\u2003", True), i + 1
    if t == "{":
        return _seq(tk, i + 1, up, "}")
    if t[0].isalpha():                                     # a name: upright if longer than a letter, a function, in a
        upright = up or len(t) > 1 or t in FUNCS or (not t.isascii() and t.isupper())   # subscript, or Greek capital
        return _r(t, upright), i + 1
    return _r(t, t[0].isdigit()), i + 1


def _seq(tk, i, up, stop=None):
    out = []
    while i < len(tk) and tk[i] != stop:
        if tk[i].isspace():
            i += 1
            continue
        x, i = _atom(tk, i, up)
        sb = sp = None
        while i < len(tk) and tk[i] in ("_", "^"):
            k = tk[i]
            a, i = _arg(tk, i + 1, up or k == "_")
            sb, sp = (a, sp) if k == "_" else (sb, a)
        if sb is not None and sp is not None:
            x = f"<m:sSubSup><m:e>{x}</m:e><m:sub>{sb}</m:sub><m:sup>{sp}</m:sup></m:sSubSup>"
        elif sb is not None:
            x = f"<m:sSub><m:e>{x}</m:e><m:sub>{sb}</m:sub></m:sSub>"
        elif sp is not None:
            x = f"<m:sSup><m:e>{x}</m:e><m:sup>{sp}</m:sup></m:sSup>"
        out.append(x)
    return "".join(out), (i + 1 if stop else i)


def omml(tex):
    return _seq(TOK.findall(tex), 0, False)[0]


# ==== THE WORD DOCUMENT ===============================================================================================
def _insert(parent, el, before):
    """el into parent ahead of the first child named in before (the order the schema asks), else at the end."""
    for child in parent:
        if child.tag in {qn(f"w:{n}") for n in before}:
            child.addprevious(el)
            return
    parent.append(el)


class Draft:
    def __init__(self):
        self.d = d = Document()
        self.n = {"Table": 0, "Figure": 0}
        sec = d.sections[0]
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2.5)
        st = d.styles
        self._font(st["Normal"], BODY, 10.5, INK)
        st["Normal"].paragraph_format.space_after = Pt(6)
        st["Normal"].paragraph_format.line_spacing = 1.1
        for name, size, before in (("Heading 1", 16, 0), ("Heading 2", 12.5, 14)):
            self._font(st[name], BODY, size, BLUE, bold=True)
            pf = st[name].paragraph_format
            pf.space_before, pf.space_after, pf.keep_with_next = Pt(before), Pt(6), True
        st["Heading 1"].paragraph_format.page_break_before = True
        self._font(st["Caption"], BODY, 9, GREY, bold=False, italic=False)
        st["Caption"].paragraph_format.space_after = Pt(4)
        upd = OxmlElement("w:updateFields")                  # Word fills the contents and the numbers on opening
        upd.set(qn("w:val"), "true")
        _insert(d.settings.element, upd, ("hdrShapeDefaults", "footnotePr", "endnotePr", "compat", "docVars", "rsids",
                                          "mathPr", "themeFontLang", "clrSchemeMapping", "shapeDefaults",
                                          "decimalSymbol", "listSeparator"))
        zoom = d.settings.element.find(qn("w:zoom"))         # the template's zoom lacks the percent the schema asks
        if zoom is not None and zoom.get(qn("w:percent")) is None:
            zoom.set(qn("w:percent"), "100")
        foot = sec.footer.paragraphs[0]
        foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
        runs(foot, "Azores Feeder · Baseline B · draft report · page ", rich=False, size=8, color=GREY)
        foot._p.append(parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr=" PAGE "><w:r><w:t>1</w:t></w:r></w:fldSimple>'))

    @staticmethod
    def _font(style, name, size, color, bold=None, italic=None):
        f = style.font
        f.name, f.size, f.bold, f.italic = name, Pt(size), bold, italic
        f.color.rgb = color
        rpr = style.element.get_or_add_rPr()
        fonts = rpr.find(qn("w:rFonts"))
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if fonts is not None and fonts.get(qn(a)) is not None:
                del fonts.attrib[qn(a)]
        col = rpr.find(qn("w:color"))
        if col is not None and col.get(qn("w:themeColor")) is not None:
            del col.attrib[qn("w:themeColor")]

    # ---- blocks ----
    def h1(self, text):
        self.d.add_heading(text, level=1)

    def h2(self, text):
        self.d.add_heading(text, level=2)

    def para(self, text, **kw):
        p = self.d.add_paragraph()
        runs(p, text, **kw)
        return p

    def method(self, text):
        p = self.d.add_paragraph()
        runs(p, "Method. ", bold=True)
        runs(p, text)

    def gap(self, text, rich=True):
        """What the group writes: in brackets, coloured, on a tinted band; to be replaced and the band removed."""
        p = self.d.add_paragraph()
        runs(p, f"[{text}]", rich=rich, italic=True, color=GAP_INK)
        shd = OxmlElement("w:shd")
        for k, v in (("w:val", "clear"), ("w:color", "auto"), ("w:fill", GAP_FILL)):
            shd.set(qn(k), v)
        p._p.get_or_add_pPr().append(shd)

    def eq(self, *texs):
        for tex in texs:
            p = self.d.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            p._p.append(parse_xml(f'<m:oMathPara {nsdecls("m")}><m:oMath>{omml(tex)}</m:oMath></m:oMathPara>'))

    def caption(self, kind, text):
        self.n[kind] += 1
        p = self.d.add_paragraph(style="Caption")
        p.add_run(f"{kind} ").bold = True
        p._p.append(parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr=" SEQ {kind} \\* ARABIC ">'
                              f'<w:r><w:rPr><w:b/></w:rPr><w:t>{self.n[kind]}</w:t></w:r></w:fldSimple>'))
        runs(p, ". " + text)
        p.paragraph_format.keep_with_next = kind == "Table"
        return p

    def source(self, *files):
        p = self.d.add_paragraph()
        runs(p, "Source: ", rich=False, size=8, color=GREY)
        runs(p, ", ".join(f"results/{f}" for f in files), rich=False, size=8, color=GREY, font=CODE)

    def table(self, header, rows, caption, source=None, widths=None, size=9, rich=(0,), code=(), decimals=None,
              right=()):
        """header: column titles; rows: lists of values (numbers are formatted and set right); rich: the columns whose
        X_ab are subscripts; code: the columns in the code font; decimals: {column: decimals}."""
        self.caption("Table", caption)
        t = self.d.add_table(rows=1, cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        borders = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            b = OxmlElement(f"w:{side}")
            for k, v in (("w:val", "single"), ("w:sz", "4"), ("w:color", RULE)):
                b.set(qn(k), v)
            borders.append(b)
        _insert(t._tbl.tblPr, borders, ("shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription"))
        if widths is None:
            first = 0.34 if len(header) > 2 else 0.6
            widths = [WIDTH * first] + [WIDTH * (1 - first) / (len(header) - 1)] * (len(header) - 1)
        decimals = decimals or {}
        trpr = t.rows[0]._tr.get_or_add_trPr()
        rep = OxmlElement("w:tblHeader")
        rep.set(qn("w:val"), "true")
        trpr.append(rep)
        for k, h in enumerate(header):
            self._cell(t.rows[0].cells[k], h, size, bold=True, rich=True, fill=HEAD_FILL)
        for row in rows:
            cells = t.add_row().cells
            for k, v in enumerate(row):
                isnum = isinstance(v, (int, float)) and not isinstance(v, bool)
                self._cell(cells[k], num(v, decimals.get(k)) if not isinstance(v, str) else v, size,
                           right=isnum or k in right, rich=k in rich, font=CODE if k in code else None)
        if len(rows) <= 25:                               # a short table stays on one page
            for row in t.rows[:-1]:
                for c in row.cells:
                    c.paragraphs[0].paragraph_format.keep_with_next = True
        for k, g in enumerate(t._tbl.tblGrid.findall(qn("w:gridCol"))):       # the grid, for LibreOffice too
            g.set(qn("w:w"), str(int(Cm(widths[k]).twips)))
        for row in t.rows:
            for k, c in enumerate(row.cells):
                c.width = Cm(widths[k])
        if source:
            self.source(*([source] if isinstance(source, str) else source))
        else:
            self.d.add_paragraph().paragraph_format.space_after = Pt(2)

    @staticmethod
    def _cell(cell, text, size, bold=False, right=False, rich=False, fill=None, font=None):
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        if right:
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        runs(p, text, rich=rich, size=size, bold=bold, font=font)
        if fill:
            shd = OxmlElement("w:shd")
            for k, v in (("w:val", "clear"), ("w:color", "auto"), ("w:fill", fill)):
                shd.set(qn(k), v)
            cell._tc.get_or_add_tcPr().append(shd)

    def figure(self, png, caption, width=15.0):
        path = os.path.join(OUT, png)
        if not os.path.exists(path):
            self.gap(f"Figure {png} is missing: run python report.py")
            return
        p = self.d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(path, width=Cm(width))
        self.caption("Figure", caption)


# ==== THE SECTIONS, IN THE ORDER OF THE SCOPE SHEET (group 1, Rev. 1) ================================================
def _route(In):
    P = In["PORTS"]
    return " – ".join(P[:4]) + f" – {P[0]}; " + " – ".join(P[4:]) + f" – {P[4]}"


def _trim(t):
    return t.get("trim", t["T_A"] - t["T_F"])


def front(D, A, sha):
    s, In, x = A["ship"], A["inputs"], A["x"]
    ds = {q: v for q, v, _ in A["datasheet"]}
    p = D.para("AZORES FEEDER", rich=False, size=11, bold=True, color=GREY)
    p.paragraph_format.space_before = Pt(140)
    D.para("Baseline B: draft design report", rich=False, size=26, bold=True, color=BLUE)
    D.para(f"A battery-electric geared container ship of {In['N_TEU']} TEU for two island loops and a transit every "
           f"week in the Azores", rich=False, size=13, color=INK)
    D.para("Ship and Ocean Systems Design 2026 · Group 1", rich=False, size=11, color=GREY)
    D.gap("The names and student numbers of the members of the group")
    p = D.para(f"Written by the program (report_doc.py, version {VERSION}) from baseline_B.json of {A['date']} "
               f"(version {A['version']}, SHA-256 {sha[:16]}…). Every number, table and figure comes from that run. "
               "Text in brackets on a tinted band, like the line above, is for the group to write; replace it and "
               "remove the band.", rich=False, size=9, color=GREY)
    p.paragraph_format.space_before = Pt(120)
    D.h1("Contents")
    p = D.d.add_paragraph()
    p._p.append(parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr=\' TOC \\o "1-2" \\h \\z \\u \'><w:r><w:t>'
                          'Right-click here and choose Update Field to build the contents.</w:t></w:r></w:fldSimple>'))

    D.h1("Summary")
    D.para(f"Baseline B is a geared container ship of {s['L']:.1f} m between perpendiculars, {s['B']:.2f} m beam, "
           f"{s['D']:.2f} m depth and {s['T']:.2f} m draught, with {s['hold'] + s['deck']} container slots "
           f"({s['hold']} in the hold, {s['deck']} on deck) for the {In['N_TEU']} TEU of the brief. Two azimuth "
           f"thrusters at the transom, {ds['installed motor power']:,.0f} kW of motors in all, drive it from swappable "
           f"battery containers: {s['N_BAT']} of {In['E_BAT']:.1f} MWh, stacked in an open-top hold amidships and "
           f"swapped at {' and '.join(In['SWAP_PORTS'])}. Two cranes on the centreline work the cargo and the "
           f"batteries. The two island loops and the transit take {ds['week (sea + port)']:.0f} h of the week at "
           f"{x['V_OP']:.1f} kn. The price is {ds['price (without the battery sets)'] / 1e6:.2f} M€ without the "
           f"battery sets, and the required freight rate {ds['RFR']:,.0f} € per TEU carried.")
    D.gap("Summary: the main findings and the design decisions, written last")


def d1(D, A, R):
    s, e, In, x = A["ship"], A["economics"], A["inputs"], A["x"]
    pw = quantities("D3_power.csv")
    D.h1("D1 Design Basis")
    D.method("the owner's requirements of 0.2 Ship Design Project (Baseline B, p. 5) with Rev. 1 of the scope sheet "
             "(26-11-2026: operating speed 7 kn, azimuth propellers, open-top battery containers), and every input "
             "of the program. Each input carries a tag: given or chosen, assumed, rule, or to be checked; Appendix A "
             "lists them all with their sources.")
    D.h2("STU-D1.1 Owner's requirements and port limits")
    usable = In["E_BAT"] * In["DoD"] * In["AGEING"]
    D.table(["Requirement", "Value"],
            [["Cargo", f"{In['N_TEU']} TEU at {In['t_per_TEU']:.0f} t per TEU: {s['cargo']:,.0f} t"],
             ["Battery containers", f"20 ft, {In['E_BAT']:.1f} MWh and {In['m_BAT']:.0f} t each, carried as "
                                    f"deadweight; {usable:.2f} MWh usable each (depth of discharge {In['DoD']:.0%}, "
                                    f"{In['AGEING']:.0%} left at the end of life)"],
             ["Service", "two island loops and the transit every week: " + _route(In)],
             ["Battery swap", f"at {' and '.join(In['SWAP_PORTS'])}; one set for one loop plus the transit, "
                              f"× {In['BAT_RESERVE']:.2f} reserve"],
             ["Speeds", f"service {In['V']:.0f} kn; operating 7 kn (Rev. 1); mainland transit on the gensets "
                        f"{In['V_TR']:.0f} kn"],
             ["Propulsion", f"{In['N_AZ']} azimuth thrusters at the transom, electric motors (Rev. 1)"]],
            "The owner's requirements", widths=[4.0, 12.0], rich=())
    rows = []
    for i, p in enumerate(In["PORTS"]):
        rows.append([p, In["LOAD"][i], In["DISCH"][i], e["wk"]["boxes"][i], e["wk"]["t_port"][i], In["DIST"][i]])
    D.table(["Port", "Loaded [TEU]", "Discharged [TEU]", "Moves", "Time in port [h]", "Leg to the next [nm]"], rows,
            "The route, the cargo at each call and the time in port", "D4_voyage.csv", widths=[3.6, 2.2, 2.6, 2.0,
                                                                                          2.6, 3.0],
            rich=(), decimals={1: 0, 2: 0, 3: 0, 4: 1, 5: 0})
    D.para(f"The distances are great-circle distances × {In['ROUTE_FACTOR']:.2f}; the week sails "
           f"{sum(In['DIST']):,.0f} nm. The cargo per call, the crane rate of {In['CRANE_RATE']:.0f} moves an hour "
           f"and the swap rate of {In['SWAP_RATE']:.0f} are assumed; the time in port includes "
           f"{e['wk']['swap_h']:.1f} h of swap at each hub, beside the cargo work.")
    D.gap("To complete: the depth, length and air-draught limits of each of the eight ports, with the source of each "
          "(port authority, pilot guide); the measured distances and the real cargo per call. This part is the "
          "group's own work")
    D.h2("STU-D1.2 Laws and regulations")
    D.table(["Rule", "Applies?", "Why"],
            [[r["rule"], "yes" if r["applies"] else "no", r["why"]] for r in A["compliance"]["rules"]]
            + [["Load lines (ICLL 1966/88)", "yes", f"type {In['FB_TYPE']} freeboard, D7.4"],
               ["Intact stability (IS Code 2008)", "yes", "GM and GZ of the loading conditions, D7.2"],
               ["North-East Atlantic ECA (MEPC.407(84))", "yes", "only on the mainland trip, on the gensets: NOx "
                                                                   "Tier III and 0.10 % sulphur"],
               ["Class rules for battery power", "yes", "fire, ventilation, gas detection, securing; D7.5"]],
            "The rules and whether they apply", widths=[5.0, 1.8, 9.2], rich=(), size=8.5)
    D.gap("To complete: the flag-state requirements for domestic voyages in the Azores, and the environmental "
          "targets the owner sets")
    D.h2("STU-D1.3 Operating speeds")
    D.method("trial speed in calm water, clean hull, at the design draught with the motors at the service power; top "
             "speed at the installed motor power (Holtrop and Mennen 1982; Holtrop 1984). The operating speed is the "
             "least that keeps both loops and the transit in one week (D6).")
    rows = ["service speed V", "trial speed", "top speed", "operating speed V_OP", "transit speed V_TR (gensets)"]
    D.table(["Speed", "kn"], [[label(q), pw[q][0]] for q in rows], "The speeds", "D3_power.csv", decimals={1: 2},
            widths=[10, 6])
    D.para(f"The week needs {e['wk']['V_week']:.2f} kn with the port times above; at the 7 kn of Rev. 1 it is not "
           f"kept, so D6 takes the least speed of its grid that keeps it, {x['V_OP']:.1f} kn. At that speed the "
           f"motors give {pw['power at V_OP'][0]:,.0f} kW, "
           f"{pw['power at V_OP'][0] / pw['installed motor power'][0]:.0%} of the installed power.")
    D.gap("Discussion: Rev. 1 asks for 7 kn; say what it would take to keep the week at 7 kn (faster port work, a "
          "shorter route, a third crane) and what the extra speed costs in battery")
    _, basis = read_csv("D1_design_basis.csv")
    tags = [r[2] for r in basis]
    check = [r for r in basis if r[2] == "To be checked"]
    D.h2("Inputs still to be checked")
    D.para(f"Of the {len(basis)} inputs, {tags.count('Given or chosen')} are given or chosen, "
           f"{tags.count('Assumed')} assumed, {tags.count('Rule')} set by a rule, and {len(check)} still to be "
           "checked (Appendix A).")
    if check:
        D.table(["Input", "Value", "Comment and source"], [[r[0], r[1], r[3]] for r in check],
                "The inputs still to be checked", "D1_design_basis.csv", widths=[3.6, 2.4, 10.0], rich=(), code=(0,),
                size=8.5)


def d2(D, A, R):
    D.h1("D2 Reference Ship Database")
    D.h2("STU-D2.1 Reference ships")
    D.gap("Reference ships: a table of at least 8 small geared container ships and battery ships, with name, year, "
          "TEU, L_BP, B, T, D, deadweight, displacement, light ship, installed power, battery energy and speed, and "
          "the source of each; other families as the chosen hull needs (a PSV-type hull, for instance)")
    D.h2("STU-D2.2 Regressions and bounds")
    D.para("The program chooses the rows and tiers of the hold directly: the statistics of the Design Manual are for "
           "ships of 300 TEU and more, and Stage 1 prints them as a comparison only.")
    D.gap("Regressions: the group's own fits from its reference ships, with their bounds and the place of Baseline B "
          "in them")


def d3(D, A, R):
    s, In, rv = A["ship"], A["inputs"], A["reviews"]
    sm, pw = quantities("D3_ship_model.csv"), quantities("D3_power.csv")
    D.h1("D3 Ship Model")
    D.method("the volume-carrier sequence of Papanikolaou (2026, Table 1.9), in Stages 1 to 4 of the course program: "
             "the container stowage sets the length, beam and depth; the hull is the KCS form varied by Lackenby "
             "(1950) to the block coefficient and LCB; the battery set comes from the power at the operating speed, "
             "inside the rounds; the weights and the deadweight are balanced against the displacement; the loading "
             "conditions are checked for stability.")
    D.h2("STU-D3.1 Main dimensions, form coefficients and tonnage")
    names = ["L_BP", "B", "D", "T", "C_B", "C_P", "C_M", "C_WP", "C_VP", "LCB", "displacement", "GT", "NT"]
    D.table(["Quantity", "Value", "Unit"], [[label(q), sm[q][0], unit(sm[q][1])] for q in names],
            "Main dimensions, form coefficients and tonnage", "D3_ship_model.csv", widths=[7, 5, 4],
            decimals={1: None})
    D.eq(r"Δ = 1.030 C_B L B T", r"GT = K_1 V", r"K_1 = 0.2 + 0.02 log_{10} V")
    D.para(f"Displacement in tonnes of sea water with the shell; gross tonnage by ITC 69 from the enclosed volume V "
           f"(IMO 1969). The ratios are L/B {s['L'] / s['B']:.2f}, B/T {s['B'] / s['T']:.2f} and "
           f"B/D {s['B'] / s['D']:.2f}: short and wide for a KCS-like hull and outside the range of Holtrop–Mennen "
           f"in L/B and B/T.")
    D.gap("Discussion: the main ratios and form coefficients against the reference ships, and whether a PSV-type "
          "parent hull would suit the ship better")

    D.h2("STU-D3.2 Light ship and deadweight, with their centres")
    D.method("light ship by weight groups (Papanikolaou 2026; Watson 1998; Schneekluth and Bertram 1998), with the "
             "electric plant, the fixed battery system and the two cranes; the battery containers are deadweight. "
             "KG of each item from its place; LCG from its position along the ship, the steel at the centre of the "
             "hull volume to the deck.")
    _, w = read_csv("D3_weights.csv")
    dep = {r[1]: r for r in w if r[0] == "departure"}
    arr = {r[1]: r for r in w if r[0] == "arrival"}
    D.table(["Item", "W departure [t]", "W arrival [t]", "KG [m]", "LCG [m from AP]"],
            [[k, dep[k][2], arr[k][2], dep[k][3], dep[k][4]] for k in dep if k != "TOTAL"]
            + [["total (KG and LCG at departure)", dep["TOTAL"][2], arr["TOTAL"][2], dep["TOTAL"][3], dep["TOTAL"][4]]],
            "Weights and centres at departure and at arrival", "D3_weights.csv", widths=[5.2, 2.8, 2.8, 2.4, 2.8],
            rich=(), decimals={3: 2, 4: 2})
    tr = rv["weights"]["trim"]["departure"]
    D.eq(r"t = \frac{Δ (x_B − x_G)}{100 MCT}")
    D.para(f"Light ship {s['LWT']:,.0f} t and deadweight {s['DWT']:,.0f} t make the displacement of "
           f"{s['Delta']:,.0f} t; the {s['N_BAT']} battery containers weigh {s['N_BAT'] * In['m_BAT']:,.0f} t. At "
           f"departure the centre of gravity lies {tr['LCB'] - tr['c']['LCG']:.2f} m aft of the centre of buoyancy, "
           f"which trims the ship {_trim(tr):.2f} m by the stern (aft {tr['T_A']:.2f} m, forward {tr['T_F']:.2f} m; "
           f"x from the aft perpendicular, trim + by the stern; Papanikolaou 2026, 2.18).")
    D.figure("fig_D3_trim.png", "The trim of each loading condition", width=12)
    D.gap("To complete: the balance in trim. The program reports the trim and checks the port draughts at even keel; "
          "close the balance with ballast forward, the place of the battery stack or the tank positions, or justify "
          "the trim. Check the crane and battery masses with the makers")

    D.h2("STU-D3.3 Power and propulsion, electric load and the battery")
    D.method(f"resistance by Holtrop and Mennen (1982) with Holtrop's (1984) twin-screw wake, thrust deduction and "
             f"relative-rotative efficiency for the {In['N_AZ']} azimuth thrusters, their housings as appendages; "
             f"open-water efficiency η_0 = {In['ETA0']:.2f}, as the scope sheet asks; blade-area ratio by Keller's "
             f"criterion (Keller 1966); the electric chain from the battery to the propeller.")
    D.eq(r"R_T = R_F (1 + k_1) + R_{APP} + R_W + R_B + R_{TR} + R_A",
         r"η_D = η_H η_R η_0", r"η_H = \frac{1 − t}{1 − w}", r"P_B = \frac{P_E}{η_D η_{S}}",
         r"P = P_B (1 + \text{sea margin})")
    order = ["service speed V", "Froude number", "RT", "friction x (1+k1)", "wave", "appendages", "PE",
             "w (twin screw)", "t (twin screw)", "eta_H", "eta_R", "eta_0", "eta_D", "propeller D", "AE/A0",
             "PB calm, both units", "service power (sea margin)", "installed motor power", "Admiralty power, check",
             "operating speed V_OP", "power at V_OP", "transit speed V_TR (gensets)", "power at V_TR"]
    D.table(["Quantity", "Value", "Unit"], [[label(q), pw[q][0], unit(pw[q][1])] for q in order],
            "Resistance, propulsion and power", "D3_power.csv", widths=[7, 5, 4])
    D.para(f"At {In['V']:.0f} kn the total resistance is {pw['RT'][0]:,.1f} kN and the effective power "
           f"{pw['PE'][0]:,.0f} kW; with η_D = {pw['eta_D'][0]:.3f} the calm-water power of both units is "
           f"{pw['PB calm, both units'][0]:,.0f} kW, the service power {pw['service power (sea margin)'][0]:,.0f} kW "
           f"and the installed motor power {pw['installed motor power'][0]:,.0f} kW. The Admiralty formula, as a "
           f"check, gives {pw['Admiralty power, check'][0]:,.0f} kW.")
    if os.path.exists(os.path.join(OUT, "D3_speed_power.csv")):
        _, sp = read_csv("D3_speed_power.csv")
        D.figure("fig_D3_speed_power.png", "Speed and brake power in calm water and with the sea margin, at the "
                 "design draught")
        D.table(["Speed [kn]", "Fn", "P_E [kW]", "P_B, calm water [kW]",
                 f"P_B + {In['SEA_POWER']:.0%} sea margin [kW]"], sp, "The speed-power curve", "D3_speed_power.csv",
                widths=[2.6, 2.4, 3.4, 3.6, 4.0], rich=(), decimals={0: 1, 1: 3, 2: 0, 3: 0, 4: 0}, size=8.5)
    D.gap("To complete: the propeller selection with a cavitation check, and the side thruster (SP02 goes further). "
          "Discussion: the shape of the curve and the low load at the operating speed")
    el = s["el"]
    D.method("electric load of each condition as the installed power times its load factor, summed over the consumer "
             "groups (Klein Woud and Stapersma 2002), at sea, manoeuvring and in port; the bow thruster from its "
             "thrust (Papanikolaou 2026, 5.4, after Brix 1993). Everything runs from the battery; the gensets run "
             "only on the mainland trip.")
    D.eq(r"P_c = Σ_i P_i k_{i,c}")
    cond = ("sea", "manoeuvring", "port")
    D.table(["Consumer group", "Installed [kW]", "At sea [kW]", "Manoeuvring [kW]", "In port [kW]"],
            [[n, kw] + [kw * lf[c] for c in cond] for n, kw, lf in el["rows"]]
            + [["total", ""] + [el["load"][c] for c in cond]],
            "Electric load by consumer group", widths=[5.6, 2.6, 2.6, 2.6, 2.6], rich=(),
            decimals={k: 0 for k in range(1, 5)})
    D.figure("fig_D3_electric.png", "The electric load of each condition by consumer group")
    ch = el["charges"]
    parts = ["sea", "manoeuvring", "islands", "cranes", "hubs"]
    D.table(["Energy from the battery [MWh]"] + [f"loop {c['loop']} + transit" for c in ch],
            [[p] + [c["parts"][p] for c in ch] for p in parts] + [["total"] + [c["MWh"] for c in ch]],
            "The energy of each battery set, by part", "D3_power.csv", widths=[7, 4.5, 4.5], rich=(),
            decimals={1: 2, 2: 2})
    D.eq(r"N_{BAT} = \frac{E_{loop} × \text{reserve}}{E_{BAT} DoD f_{ageing}}")
    D.para(f"The larger set needs {el['E_need']:.1f} MWh usable with the reserve of {In['BAT_RESERVE']:.2f}; one "
           f"container gives {el['per_box']:.3f} MWh usable, so the ship carries {el['N_BAT']} containers "
           f"({el['N_BAT'] * In['E_BAT']:.1f} MWh nominal). For the mainland trip one genset of "
           f"{el['gen_kw']} kWe runs both motors at {In['V_TR']:.0f} kn with the sea margin ({el['P_gen_need']:.0f} "
           f"kWe needed); {el['n_dg']} are fitted, and the trip burns {el['mgo_trip']:.1f} t of MGO.")
    D.gap("To complete: the electric power estimate checked against makers' data, and the battery chemistry and "
          "supplier (SP02.8). Discussion: the load factors, which are assumed")

    D.h2("STU-D3.4 Subdivision and capacities")
    D.method("the length is built from its parts: the thruster room and the machinery space aft, with deck bays over "
             "them and the aft crane's foundation; the cargo holds of two bays; the battery hold amidships, closed by "
             "an extra bulkhead, with the forward crane's foundation; the auxiliary machinery space and the fore peak "
             "under the forward house.")
    keys = ["cargo bays", "rows in the hold", "tiers in the hold", "tiers on deck", "TEU in the hold", "TEU on deck",
            "TEU capacity", "hatch coaming h_CO", "aft block (aft peak + machinery space)",
            "forward block (auxiliary machinery + fore peak)", "battery bays", "battery slots", "battery containers",
            "MGO on board", "tank volume: MGO", "tank volume: fresh water", "tank volume: lubricating oil"]
    D.table(["Quantity", "Value", "Unit"], [[label(q), sm[q][0], unit(sm[q][1])] for q in keys if q in sm],
            "The subdivision and the capacities", "D3_ship_model.csv", widths=[8, 4, 4])
    D.gap("To complete: the watertight bulkheads with their positions, the double bottom and the ballast tanks, on "
          "the general arrangement")


def d4(D, A, R):
    e, In, s = A["economics"], A["inputs"], A["ship"]
    voy, fin, wk = e["voy"], e["fin"], e["wk"]
    D.h1("D4 Voyage and Financial Model")
    D.h2("STU-D4.1 Voyage model")
    D.method(f"time at sea at the operating speed, with {In['SEA_MARGIN'] - 1:.0%} on the distance; time in port "
             "from the moves, the cranes and the fixed time per call, the swap at the hubs beside the cargo work; "
             "energy on each leg from the battery; dues per call; electricity bought at the swap stations.")
    _, rows = read_csv("D4_voyage.csv")
    out = []
    for kind, where, h, teu, mwh, cost, nm in rows:
        name = {"call": f"in port: {where}", "leg": f"at sea: {where.replace(' - ', ' – ')}",
                "week": "the week", "year": f"a year ({where})"}[kind]
        out.append([name, h, teu, mwh, cost, nm])
    D.table(["", "Hours", "TEU on board", "Energy [MWh]", "Dues or cost [€]", "Distance [nm]"], out,
            "The week and the year", "D4_voyage.csv", widths=[5.4, 1.8, 2.0, 2.0, 2.6, 2.2], rich=(),
            decimals={1: 1, 2: 0, 3: 1, 4: 0, 5: 0}, size=8.5)
    D.para(f"The week takes {voy['Tv']:.0f} h of {wk['week']:.0f} h ({voy['spare']:.1f} h to spare after the buffer of "
           f"{In['BUFFER']:.0f} h), uses {voy['kwh_week'] / 1000:.1f} MWh bought ashore and carries "
           f"{voy['teu_year']:,.0f} TEU a year in {voy['Z']:.1f} weeks of service. A battery set is swapped at each "
           f"hub ({wk['swap_h']:.1f} h for {s['N_BAT']} containers, two moves each).")
    D.gap("Discussion: the time margin of the week, which leg uses most energy, and the charging rate ashore that a "
          "set needs while the ship sails the other loop")

    D.h2("STU-D4.2 Financial model")
    D.method(f"building cost by the nine groups of the course model, with the extras for the battery system and the "
             f"open-top cells; the battery sets ({In['N_SETS']} in the rotation, {In['PRICE_BAT_KWH']:.0f} € per "
             f"kWh) "
             f"paid as a yearly charge; cash flows over {In['LIFE']} years at {In['DISCOUNT']:.0%}; the required "
             f"freight rate (RFR) is the freight per TEU that makes the net present value zero (Buxton 1976).")
    D.eq(r"NPV = −\text{price} + Σ_{t=1}^{N} \frac{RFR · TEU_{year} − C_{year}}{(1 + i)^t}"
         r" + \frac{\text{scrap}}{(1 + i)^N} = 0")
    _, f = read_csv("D4_finance.csv")
    cost = [[r[1], r[2], r[3], r[4]] for r in f if r[0] in ("building cost", "external item")]
    cost.append(["price (with design, yard overheads and profit)", "", "", [r for r in f if r[0] == "price"][0][4]])
    D.table(["Group", "Materials and equipment [€]", "Labour [€]", "Total [€]"], cost,
            "Building cost by group, and the price", "D4_finance.csv", widths=[6.4, 3.4, 2.8, 3.4], rich=(),
            decimals={1: 0, 2: 0, 3: 0})
    D.table(["Result", "Value"],
            [["price, without the battery sets [€]", e["bc"]["price"]],
             [f"battery sets: {In['N_SETS']} × {voy['set_eur'] / 1e6:.2f} M€, yearly charge [€]", voy["bat_year"]],
             ["electricity a year [€]", voy["kwh_year"] * In["PRICE_EL"]],
             ["capital cost a year [€]", fin["capital_year"]], ["loan [€]", fin["loan"]],
             ["equity [€]", fin["equity"]],
             ["required freight rate, RFR [€/TEU]", fin["RFR"]],
             ["RFR of the ship's own costs [€/TEU]", fin["RFR_ship"]]],
            "The finance", "D4_finance.csv", widths=[10, 6], rich=(), decimals={1: 0})
    D.table(["Freight / RFR", "Freight [€/TEU]", "NPV [€]", "IRR", "Payback [years]"],
            [[c["k"], c["freight"], c["NPV"], c["IRR"], c["payback"]] for c in fin["curve"]],
            "NPV, IRR and payback at freights around the RFR", widths=[3, 3.2, 4, 2.8, 3], rich=(),
            decimals={0: 2, 1: 0, 2: 0, 3: 3, 4: 1})
    D.para(f"The price is {e['bc']['price'] / 1e6:.2f} M€ without the battery sets, which cost "
           f"{voy['bat_year'] / 1e6:.2f} M€ a year. The RFR is {fin['RFR']:,.0f} € per TEU carried; the ship's own "
           f"costs (capital, operation, electricity and batteries, without port dues and cargo handling) need "
           f"{fin['RFR_ship']:,.0f} €.")
    D.gap("Discussion: which costs drive the RFR (the battery sets first; see the tornado of D6), and leasing the "
          "battery sets against buying them")


def d5(D, A, R):
    D.h1("D5 Validation Note")
    D.h2("STU-D5.1 Validation against reference ships")
    D.gap("To complete: Baseline B against the reference families chosen in D2, with the choice justified; the error "
          "of each quantity (light ship weight, propulsive power, electric generation power, newbuilding cost); the "
          "model corrected where needed. The program has no fits for ships this small: the comparison is the "
          "group's own work")


def d6(D, A, R):
    In, x, s = A["inputs"], A["x"], A["ship"]
    head, cand = read_csv("D6_candidates.csv")
    col = {h: k for k, h in enumerate(head)}
    D.h1("D6 Optimization Report")
    D.h2("STU-D6.1 Minimum battery capacity that completes both loops in one week")
    combos = len(In["COMBOS"])
    D.method(f"every combination of the design variables is closed by Stages 1 to 4 and judged: {combos} versions of "
             f"the cross-section (with or without one more row, with or without one more tier); the coaming height "
             f"h_CO at " + ", ".join(num(v, 1) for v in In["H_CO_RANGE"]) + " m; the operating speed at "
             + ", ".join(num(v, 2) for v in In["V_OP_RANGE"]) + " kn; the cargo bays aft of the battery stack, "
             + " or ".join(str(v) for v in In["BATT_AFT_RANGE"]) + "; the deck bays over the machinery space, "
             + " or ".join(str(v) for v in In["MR_BAYS_RANGE"]) + ". The constraints: stability and freeboard, at "
             f"least {In['N_TEU']} TEU, the week, the heel while a crane lifts (at most {In['HEEL_MAX']:.0f}°, or "
             f"anti-heeling water up to {In['ANTI_HEEL_T']:.0f} t), the walkway headroom of {In['WALK_H']:.1f} m "
             f"under the outer deck columns, and every stack within the reach of a crane. Of the feasible candidates "
             f"the one with the fewest battery containers is chosen, ties to the least RFR.")
    names = ["closing", "stability", "capacity", "week", "crane lift", "walkway", "crane reach"]
    fails = [[n, sum(1 for r in cand if n in str(r[col["failed"]]))] for n in names]
    feas = [r for r in cand if r[col["feasible"]] is True]
    D.table(["Constraint", "Candidates that fail it"], fails,
            f"The {len(cand)} candidates against the constraints (a candidate can fail several)", "D6_candidates.csv",
            widths=[8, 8], rich=())
    feas.sort(key=lambda r: (r[col["N_BAT"]], r[col["RFR"]]))
    D.table(["Rows", "Tiers", "h_CO [m]", "V_OP [kn]", "Bays aft", "Batteries", "Usable [MWh]", "Week [h]",
             "RFR [€/TEU]", "TEU"],
            [[In["N_ROWS"] + r[col["add_row"]], In["N_TIERS"] + r[col["add_tier"]],
              r[col["h_CO"]], r[col["V_OP"]], r[col["batt_aft"]], r[col["N_BAT"]], r[col["MWh"]], r[col["week_h"]],
              r[col["RFR"]], r[col["TEU"]]] for r in feas],
            "The feasible candidates, fewest batteries first", "D6_candidates.csv",
            widths=[1.3, 1.3, 1.5, 1.6, 1.5, 1.7, 2.0, 1.6, 2.0, 1.5], rich=(),
            decimals={2: 1, 3: 2, 6: 1, 7: 1, 8: 0}, size=8.5)
    best = [r for r in feas if abs(r[col["V_OP"]] - x["V_OP"]) < 1e-9 and r[col["batt_aft"]] == x["batt_aft"]
            and r[col["add_row"]] == x["add_row"] and r[col["add_tier"]] == x["add_tier"]
            and abs(r[col["h_CO"]] - x["h_CO"]) < 1e-9][0]
    bind = {k: best[col[f"margin {k}"]] for k in ("stability", "capacity", "week", "crane lift", "walkway",
                                                   "crane reach")}
    D.table(["Constraint", "Margin of Baseline B"], [[k, f"{v:+.1%}".replace("-", "−")] for k, v in bind.items()],
            "The margins of Baseline B (0 % is active)", "D6_candidates.csv", widths=[8, 8], rich=(), right=(1,))
    act = sorted(bind, key=lambda k: bind[k])[:3]
    D.para(f"{len(feas)} of the {len(cand)} candidates meet every constraint. Baseline B carries {s['N_BAT']} battery "
           f"containers at {x['V_OP']:.1f} kn. The active constraints are the " + ", the ".join(act) + ".")
    _, bs = read_csv("D6_by_speed.csv")
    D.table(["V_OP [kn]", "Batteries", "Usable [MWh]", "Week kept", "RFR [€/TEU]"],
            [[r[0], r[1], r[2], r[3], r[4]] for r in bs],
            "The battery that the week costs: the least battery at each speed (every other constraint met)",
            "D6_by_speed.csv", widths=[3, 3, 3.4, 3, 3.6], rich=(), decimals={0: 2, 2: 1, 4: 0})
    D.figure("fig_D6_battery_speed.png", "The least battery at each operating speed")
    D.figure("fig_D6_pareto.png", "The feasible candidates: batteries against RFR")
    _, torn = read_csv("D6_tornado.csv")
    D.figure("fig_D6_tornado.png", f"The sensitivity of Baseline B, each input {In['TORNADO']:.0%} lower and higher")
    D.table(["Input", "Base", "Batteries −", "Batteries +", "RFR −", "RFR +"], [r[:6] for r in torn],
            f"Sensitivity: each input {In['TORNADO']:.0%} lower (−) and higher (+), the others as given",
            "D6_tornado.csv", widths=[3.6, 2.4, 2.5, 2.5, 2.5, 2.5], rich=(), code=(0,), decimals={4: 0, 5: 0})
    D.gap("Discussion: why the least battery is the objective, what the speed costs, which inputs move the battery "
          "and the RFR most (the reserve and the route), and how robust the choice is")
    D.h2("STU-D6.2 Code flowchart (ISO 5807)")
    D.gap("Insert the flowchart of the program to ISO 5807 (ISO 1985): the inputs, Stages 1 to 3 with the battery "
          "inside the rounds, Stage 4 and the ballast loop, the evaluation (the week, the costs, the rules) and the "
          "optimization; in the symbols of ISO 5807, matching the code")


def d7(D, A, R):
    c, In, s4, rv, s = A["compliance"], A["inputs"], A["stage4"], A["reviews"], A["ship"]
    D.h1("D7 Compliance Sheet")
    D.h2("STU-D7.1 EEDI and CII: why they do not apply, and energy per TEU-mile")
    D.method("MARPOL Annex VI, Regulations 19.3, 24 and 28 (IMO 2021), and the thresholds of the EU ETS and FuelEU "
             "Maritime (European Union 2023a, 2023b); energy per TEU-nm from the battery energy of the week and the "
             "TEU carried on each leg.")
    D.table(["Rule", "Applies?", "Why"], [[r["rule"], "no" if not r["applies"] else "yes", r["why"]]
                                          for r in c["rules"]],
            "EEDI, CII, ETS and FuelEU", "D7_compliance.csv", widths=[5.0, 1.8, 9.2], rich=(), size=8.5)
    ep = c["epm"]
    D.eq(r"e = \frac{E_{week}}{Σ_{legs} TEU · nm}")
    D.para(f"The week takes {ep['kWh']:,.0f} kWh from the batteries for {ep['teu_nm']:,.0f} TEU-nm: "
           f"{ep['kWh_TEU_nm']:.3f} kWh per TEU-nm. With the grid that charges the batteries at the assumed carbon "
           f"intensity, that is {ep['g_CO2_TEU_nm']:.0f} g CO₂ per TEU-nm (information).")
    eca = c["eca"]
    D.para(f"The North-East Atlantic Emission Control Area (IMO 2026) covers {eca['nm']:.0f} nm of the mainland trip, "
           f"on the gensets: {eca['mgo']:.1f} t of MGO inside the area, {In['MGO_S']:.2f} % sulphur against the "
           f"0.10 % limit, and NOx Tier III by an SCR on the {eca['gen_kw']} kWe gensets.")
    D.gap("Discussion: the carbon intensity of the Azores grid, and how the ship compares per TEU-nm with a diesel "
          "feeder")

    D.h2("STU-D7.2 Intact stability, and stability while the crane lifts")
    D.method(f"GM of each loading condition with the free-surface correction, at least {In['GM_MIN']:.2f} m "
             f"(Papanikolaou 2026, 2.18.7); GZ at small angles by the wall-sided formula (Tupper 2013; Biran and "
             f"López-Pulido 2014); the heel while a crane holds its load over the quay, the load at the jib head.")
    D.eq(r"GZ = sin φ (GM + \frac{1}{2} BM tan^2 φ)", r"tan θ = \frac{m y}{(Δ + m) GM_{lift}}")
    trim = rv["weights"]["trim"]
    conds = [("full load, departure", "dep", "departure"), ("full load, arrival", "arr", "arrival"),
             ("ballast, departure", "bal_dep", "ballast departure"), ("ballast, arrival", "bal_arr", "ballast arrival")]
    D.table(["Condition", "Δ [t]", "T [m]", "KG [m]", "Free surface [m]", "GM [m]", "Trim [m]"],
            [[n, s4[k]["Delta"], s4[k]["T"], s4[k]["KG"], s4[k]["FS"], s4[k]["GM"], _trim(trim[t])]
             for n, k, t in conds],
            "The loading conditions (trim + by the stern)", widths=[4.0, 2.0, 1.8, 1.8, 2.4, 1.8, 2.2], rich=(),
            decimals={1: 0, 2: 2, 3: 2, 4: 3, 5: 2, 6: 2})
    D.figure("fig_D7_gz.png", "GZ to 10° at departure and at arrival, wall-sided", width=12)
    D.table(["Load", "Condition", "Mass [t]", "Out [m]", "GM lifting [m]", "Heel [°]", "Anti-heeling [t]"],
            [[l["crane"], l["cond"], l["m"], l["y"], l["GM"], l["heel"], l["anti"] if l["heel"] > In["HEEL_MAX"]
              else "not needed"] for l in s4["lifts"]],
            f"The heel while a crane lifts (limit {In['HEEL_MAX']:.0f}°)", "D7_compliance.csv",
            widths=[3.0, 2.8, 1.8, 1.8, 2.4, 1.8, 2.4], rich=(), decimals={2: 0, 3: 1, 4: 2, 5: 1, 6: 0}, size=8.5)
    gz = rv["gz"]["departure"]
    D.para(f"GM is {s4['dep']['GM']:.2f} m at departure and {s4['arr']['GM']:.2f} m at arrival; the battery stack low "
           f"in the hold keeps the ship stiff. The wall-sided formula holds to {gz['phi_deck']:.1f}°. The largest "
           f"heel while a crane lifts is {max(l['heel'] for l in s4['lifts']):.1f}°.")
    D.gap("To complete: the full GZ curve and the weather criterion (IS Code 2008), the ballast conditions with the "
          "ballast plan, and the roll period of a stiff ship")

    D.h2("STU-D7.3 Draught at every port")
    D.table(["Port", "Arrival [m]", "Departure [m]", "Limit [m]"],
            [[p["port"], p["arr"], p["dep"], p["limit"] if p["limit"] is not None else "to be found"]
             for p in c["ports"]],
            "The draught at each port, even keel", "D7_compliance.csv", widths=[5.2, 3.6, 3.6, 3.6], rich=(),
            decimals={1: 2, 2: 2, 3: 1}, right=(3,))
    D.gap("To complete: the depth limit of each port (D1.1) and the margin, with the trim of D3.2")

    fb = A["freeboard"]
    D.h2("STU-D7.4 Freeboard")
    D.method(f"International Convention on Load Lines (IMO 1966), type {In['FB_TYPE']} ship.")
    D.table(["Freeboard", "Value"],
            [["required summer freeboard [mm]", num(fb["F_S"], 0)],
             ["freeboard at the design draught [mm]", num(fb["F_built"], 0)],
             ["greatest draught allowed [m]", num(fb["T_max"], 2)], ["design draught [m]", num(s["T"], 2)],
             ["minimum bow height [mm]", num(fb["F_b"], 0)], ["bow height [mm]", num(fb["bow"], 0)]],
            "The freeboard", widths=[10, 6], rich=(), right=(1,))
    D.para(f"The design draught is {fb['margin'] / 1000:.2f} m below the greatest the freeboard allows, and the bow "
           f"height is {'enough' if fb['ok_bow'] else 'NOT enough'}. The depth is set by the hold tiers and the "
           f"walkway, not by the freeboard.")
    D.gap("Discussion: the corrections of the tabular freeboard, the open-top battery hold and the hatch coamings")

    D.h2("STU-D7.5 Battery system safety")
    D.gap("To complete from the class rules for battery power (DNV 2025) and IEC 62619 (IEC 2022): fire protection "
          "of the open-top battery hold, ventilation and gas detection, the securing of the containers in their "
          "cell guides at sea, and the swapping procedure (isolation before the lift, the connection after it)")


def d8(D, A, R):
    s, In = A["ship"], A["inputs"]
    D.h1("D8 General Arrangement and Hull Form")
    D.h2("STU-D8.1 Hydrostatics check")
    _, hy = read_csv("D8_hydrostatics.csv")
    D.table(["Quantity", "Design", "From", "Hull"], [[label(r[0]), r[1], r[2], r[3]] for r in hy],
            "The hull's hydrostatics against the values the design used", "D8_hydrostatics.csv",
            widths=[4.6, 2.6, 5.6, 3.2], rich=(0, 2))
    D.gap("Discussion: where the hull and the design values differ, and why")
    D.h2("DWG-D8.1 General arrangement")
    x = A["x"]
    D.para(f"The arrangement the program builds, from aft: the azimuth thruster room at the transom and the machinery "
           f"space, with {x['mr_bays']} deck bays of cargo over them; the aft crane on the centreline at the forward "
           f"end of the machinery space ({s['x_crane1']:.1f} m from the AP); {x['batt_aft']} cargo bays; the "
           f"open-top battery hold of {s['n_bb']} bays from {s['x_batt']:.1f} m; the forward crane "
           f"({s['x_crane2']:.1f} m); {s['n_B'] - x['batt_aft']} cargo bays; the auxiliary machinery space and the "
           f"fore peak under the forward house. The farthest stack is {s['reach']:.1f} m from its crane.")
    D.gap("Insert the general arrangement (A3): profile, midship section and main deck, with the main dimensions, "
          "the cargo area, the deck container layout, the battery slots and the crane reach. The simplified "
          "arrangement on the group page is a starting point")
    D.h2("STU-D8.2 Container count")
    _, cap = read_csv("D8_capacity.csv")
    D.table(["Where", "Tier", "Slots [TEU]", "z [m]", "x [m from AP]"], cap,
            "The container slots and the battery containers, tier by tier", "D8_capacity.csv",
            widths=[3.2, 2.4, 3.4, 3.4, 3.6], rich=(), decimals={3: 2, 4: 2})
    D.para(f"{s['n_B']} cargo bays, {s['n_R']} rows and {s['n_T']} tiers in the hold, {s['n_TD']} tiers on deck: "
           f"{s['hold']} TEU in the hold and {s['deck']} on deck, {s['hold'] + s['deck']} in all against "
           f"{In['N_TEU']} carried; the battery hold has {s['batt_slots']} slots for the {s['N_BAT']} battery "
           f"containers, filled from the tank top. At {In['t_per_TEU']:.0f} t per TEU the deadweight carries "
           f"{s['cargo']:,.0f} t of cargo.")
    D.gap("To complete: the bay plan, row by row, on the group's own arrangement, and the error against the targets")
    D.h2("STU-D8.3 3D hull form")
    D.para("The hull offsets give the surface of the hull point by point, for a 3D model with the containers, the "
           "bulkheads and the deckhouse.")
    D.source("D8_offsets.csv")
    D.gap("Insert: views of the 3D model with the containers in the holds and on deck, the cargo-hold bulkheads, the "
          "collision bulkhead and the deckhouse; justify the hull form")


def d9_d10(D, A, R):
    D.h1("D9 Specialization Documents")
    D.gap("Two reports, one per specialization: SP01 Longitudinal Strength Calculation and SP02 Propulsion Matching, "
          "each with its studies and drawings. A study that needs a changed Baseline uses baseline.variant(), which "
          "writes variant_SPxx.json; the Baseline B numbers of D1 to D8 stay as they are", rich=False)
    D.h1("D10 Datasheet and Presentation")
    D.h2("STU-D10.1 Datasheet")
    rows = []
    for q, v, u in A["datasheet"]:
        if q == "design variables x":
            xx = json.loads(v)
            v = (f"one more row: {'yes' if xx['add_row'] else 'no'}; one more tier: "
                 f"{'yes' if xx['add_tier'] else 'no'}; h_CO {xx['h_CO']:.1f} m; V_OP {xx['V_OP']:.1f} kn; "
                 f"{xx['batt_aft']} bays aft of the batteries; {xx['mr_bays']} deck bays over the machinery space")
            q = "design variables"
        rows.append([label(q), v, unit(u)])
    D.table(["Quantity", "Value", "Unit"], rows, "The datasheet of Baseline B", "D10_datasheet.csv",
            widths=[6, 7, 3], decimals={1: None}, right=(1,))
    D.gap("Copy these values into the one-page datasheet (template 0.4)")
    D.h2("STU-D10.2 Presentation")
    D.gap("15 minutes: the objectives and the initial concept, the computation model, the results against similar "
          "ships, the conclusions")


def back(D, A):
    D.h1("References")
    for ref in REFERENCES:
        p = D.para(ref, rich=False, size=9.5)
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.8)
        p.paragraph_format.space_after = Pt(4)
    D.gap("The group's own references: reference ships, port limits, makers' data (batteries, cranes, thrusters)")
    D.h1("Appendix A. Design basis: every input")
    D.para("Every input of the program as the run used it, with its tag and the comment that gives its source.")
    _, basis = read_csv("D1_design_basis.csv")
    D.table(["Input", "Value", "Tag", "Comment and source"], [[r[0], str(r[1]), r[2], r[3]] for r in basis],
            "The design basis", "D1_design_basis.csv", widths=[3.2, 3.0, 2.2, 7.6], rich=(), code=(0, 1), size=7.5)


def write(path=DOCX):
    """The draft report of Baseline B from baseline_B.json and results/; returns the path of the .docx."""
    A = load()                                            # checked against its SHA-256
    if not os.path.exists(os.path.join(OUT, "D10_datasheet.csv")):         # say what to do
        raise FileNotFoundError("results/ is not there yet: run python report.py first (about 9 min)")
    with open(JSON_FILE) as f:
        sha = json.load(f)["sha256"]
    D = Draft()
    front(D, A, sha)
    for section in (d1, d2, d3, d4, d5, d6, d7, d8, d9_d10):
        section(D, A, None)
    back(D, A)
    D.d.save(path)
    return path


if __name__ == "__main__":
    print(f"WRITTEN  {os.path.relpath(write())}")
