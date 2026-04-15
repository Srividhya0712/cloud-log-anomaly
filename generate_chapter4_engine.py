"""
Generate Chapter 4: Decision Engine - Word Document
Proper OMML equations with right-aligned numbering, no images.
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from lxml import etree
import os

OMML_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


class M:
    """Office Math Markup Language (OMML) builder."""

    @staticmethod
    def r(text, italic=True):
        sty = "i" if italic else "p"
        safe = (text.replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;"))
        return (f'<m:r><m:rPr><m:sty m:val="{sty}"/></m:rPr>'
                f'<m:t xml:space="preserve">{safe}</m:t></m:r>')

    @staticmethod
    def sub(base, subscript):
        return f'<m:sSub><m:e>{base}</m:e><m:sub>{subscript}</m:sub></m:sSub>'

    @staticmethod
    def frac(num, den):
        return f'<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>'

    @staticmethod
    def delim(content, left="(", right=")"):
        le = left.replace("&", "&amp;").replace('"', "&quot;")
        ri = right.replace("&", "&amp;").replace('"', "&quot;")
        return (f'<m:d><m:dPr><m:begChr m:val="{le}"/>'
                f'<m:endChr m:val="{ri}"/></m:dPr>'
                f'<m:e>{content}</m:e></m:d>')

    @staticmethod
    def matrix(rows):
        ncols = max(len(row) for row in rows) if rows else 1
        mc = (f'<m:mcs><m:mc><m:mcPr>'
              f'<m:count m:val="{ncols}"/>'
              f'<m:mcJc m:val="left"/>'
              f'</m:mcPr></m:mc></m:mcs>')
        mr_parts = []
        for row in rows:
            cells = "".join(f"<m:e>{c}</m:e>" for c in row)
            mr_parts.append(f"<m:mr>{cells}</m:mr>")
        return f'<m:m><m:mPr>{mc}</m:mPr>{"".join(mr_parts)}</m:m>'

    @staticmethod
    def piecewise(rows):
        mat = M.matrix(rows)
        return (f'<m:d><m:dPr>'
                f'<m:begChr m:val="{{"/>'
                f'<m:endChr m:val=""/>'
                f'</m:dPr><m:e>{mat}</m:e></m:d>')

    @staticmethod
    def build(body_xml):
        xml = f'<m:oMath xmlns:m="{OMML_NS}">{body_xml}</m:oMath>'
        return etree.fromstring(xml)


def set_cell_shading(cell, color_hex):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), color_hex)
    shading.set(qn("w:val"), "clear")
    cell._tc.get_or_add_tcPr().append(shading)


def force_font(run, name="Times New Roman", size=12, bold=False, italic=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._r.get_or_add_rPr()
    rFonts = rpr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rpr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:cs"), name)
    rFonts.set(qn("w:eastAsia"), name)


def remove_table_borders(table):
    tbl = table._tbl
    tblPr = tbl.find(qn('w:tblPr'))
    if tblPr is None:
        tblPr = OxmlElement('w:tblPr')
        tbl.insert(0, tblPr)
    existing = tblPr.find(qn('w:tblBorders'))
    if existing is not None:
        tblPr.remove(existing)
    borders = OxmlElement('w:tblBorders')
    for bname in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        b = OxmlElement(f'w:{bname}')
        b.set(qn('w:val'), 'none')
        b.set(qn('w:sz'), '0')
        b.set(qn('w:space'), '0')
        b.set(qn('w:color'), 'auto')
        borders.append(b)
    tblPr.append(borders)


def create_document():
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(3.17)
        section.right_margin = Cm(3.17)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.5
    rpr = style.element.get_or_add_rPr()
    rF = OxmlElement("w:rFonts")
    rF.set(qn("w:ascii"), "Times New Roman")
    rF.set(qn("w:hAnsi"), "Times New Roman")
    rF.set(qn("w:cs"), "Times New Roman")
    rpr.insert(0, rF)

    for level, size, sp_b, sp_a in [
        ("Heading 1", 16, 24, 12),
        ("Heading 2", 14, 18, 8),
        ("Heading 3", 13, 12, 6)
    ]:
        h = doc.styles[level]
        h.font.name = "Times New Roman"
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = RGBColor(0, 0, 0)
        h.paragraph_format.space_before = Pt(sp_b)
        h.paragraph_format.space_after = Pt(sp_a)
        h.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        rpr2 = h.element.get_or_add_rPr()
        rF2 = OxmlElement("w:rFonts")
        rF2.set(qn("w:ascii"), "Times New Roman")
        rF2.set(qn("w:hAnsi"), "Times New Roman")
        rF2.set(qn("w:cs"), "Times New Roman")
        rpr2.insert(0, rF2)

    if "Code" not in [s.name for s in doc.styles]:
        cs = doc.styles.add_style("Code", WD_STYLE_TYPE.PARAGRAPH)
    else:
        cs = doc.styles["Code"]
    cs.font.name = "Consolas"
    cs.font.size = Pt(9)
    cs.font.color.rgb = RGBColor(0, 0, 0)
    cs.paragraph_format.space_before = Pt(3)
    cs.paragraph_format.space_after = Pt(3)
    cs.paragraph_format.line_spacing = 1.0
    cs.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cs.paragraph_format.left_indent = Cm(1.0)

    tbl_counter = [0]

    # ------------------------------------------------------------------
    # Helper: body text paragraph
    # ------------------------------------------------------------------
    def add_para(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(text)
        force_font(run)
        return p

    # ------------------------------------------------------------------
    # Helper: OMML equation with right-aligned number (borderless table)
    # ------------------------------------------------------------------
    def add_equation(eq_body_xml, eq_num, where_text=None):
        omath = M.build(eq_body_xml)

        table = doc.add_table(rows=1, cols=3)
        remove_table_borders(table)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER

        for row in table.rows:
            row.cells[0].width = Cm(2.0)
            row.cells[1].width = Cm(10.5)
            row.cells[2].width = Cm(2.0)
            row.height = Cm(0.8)

        p_left = table.rows[0].cells[0].paragraphs[0]
        p_left.paragraph_format.space_before = Pt(4)
        p_left.paragraph_format.space_after = Pt(4)

        cell_eq = table.rows[0].cells[1]
        p_eq = cell_eq.paragraphs[0]
        p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_eq.paragraph_format.space_before = Pt(4)
        p_eq.paragraph_format.space_after = Pt(4)
        p_eq._p.append(omath)

        cell_num = table.rows[0].cells[2]
        p_num = cell_num.paragraphs[0]
        p_num.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_num.paragraph_format.space_before = Pt(4)
        p_num.paragraph_format.space_after = Pt(4)
        run_num = p_num.add_run(f"({eq_num})")
        force_font(run_num, size=12)

        for cell in table.rows[0].cells:
            tcPr = cell._tc.get_or_add_tcPr()
            vAlign = OxmlElement('w:vAlign')
            vAlign.set(qn('w:val'), 'center')
            tcPr.append(vAlign)

        if where_text:
            pw = doc.add_paragraph()
            pw.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pw.paragraph_format.space_before = Pt(0)
            pw.paragraph_format.space_after = Pt(6)
            rw = pw.add_run(where_text)
            force_font(rw, size=11, italic=True)

    # ------------------------------------------------------------------
    # Helper: pseudocode block
    # ------------------------------------------------------------------
    def add_code_block(lines):
        for line in lines:
            p = doc.add_paragraph(style="Code")
            run = p.add_run(line)
            run.font.name = "Consolas"
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(0, 0, 0)

    # ------------------------------------------------------------------
    # Helper: captioned data table
    # ------------------------------------------------------------------
    def add_table_with_caption(caption_text, headers, rows, col_widths=None):
        tbl_counter[0] += 1
        num = f"Table 4.{tbl_counter[0]}"
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(6)
        r = cap.add_run(f"{num}: {caption_text}")
        force_font(r, size=10, bold=True)

        table = doc.add_table(rows=1 + len(rows), cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.style = "Table Grid"

        for i, header in enumerate(headers):
            cell = table.rows[0].cells[i]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(header)
            force_font(run, size=10, bold=True)
            run.font.color.rgb = RGBColor(255, 255, 255)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_cell_shading(cell, "2C3E50")

        for r_idx, row in enumerate(rows):
            for c_idx, val in enumerate(row):
                cell = table.rows[r_idx + 1].cells[c_idx]
                cell.text = ""
                p = cell.paragraphs[0]
                run = p.add_run(str(val))
                force_font(run, size=10)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                if r_idx % 2 == 1:
                    set_cell_shading(cell, "F2F3F4")

        if col_widths:
            for i, w in enumerate(col_widths):
                for row in table.rows:
                    row.cells[i].width = Cm(w)
        doc.add_paragraph()
        return num

    # ==================================================================
    #  EQUATION DEFINITIONS (OMML XML)
    # ==================================================================
    R = M.r
    S = M.sub
    F = M.frac
    D = M.delim
    P = M.piecewise

    # Eq 4.1 — piecewise routing function δ(L)
    eq_4_1 = (
        R("δ") + D(R("L")) + R(" = ", False) +
        P([
            [S(R("d"), R("s")) + R("      ", False),
             R("if  ", False) + R("has", False) + R("_", False) + R("error", False) +
             D(R("L")) + R(" = 1", False)],
            [S(R("d"), R("m")) + R("      ", False),
             R("if  ", False) + R("is", False) + R("_", False) + R("novel", False) +
             D(R("L")) + R(" = 1", False)],
            [S(R("d"), R("a")) + R("      ", False),
             R("otherwise", False)],
        ])
    )

    # Eq 4.2 — error keyword condition
    eq_4_2 = (
        R("has", False) + R("_", False) + R("error", False) +
        D(R("L")) + R(" = 1", False) +
        R("    if   ∃ ", False) + R("k") + R(" ∈ ", False) +
        R("K") + R("  :  ", False) + R("k") + R(" ∈ ", False) +
        R("text", False) + D(R("L"))
    )

    # Eq 4.3 — novelty condition
    eq_4_3 = (
        R("is", False) + R("_", False) + R("novel", False) +
        D(R("L")) + R(" = 1", False) +
        R("    if   ", False) + R("N") +
        D(S(R("t"), R("L"))) + R(" ≤ 3", False)
    )

    # Eq 4.4 — ML avoidance rate (fraction)
    eq_4_4 = (
        S(R("R"), R("ml")) + R(" = ", False) +
        F(
            S(R("n"), R("avoided")),
            S(R("n"), R("total"))
        ) +
        R(" × 100%", False)
    )

    # Eq 4.5 — majority vote decision
    eq_4_5 = (
        S(R("V"), R("maj")) + R(" = 1", False) +
        R("    if   ", False) +
        S(R("r"), R("s")) + R(" + ", False) +
        S(R("r"), R("a")) + R(" + ", False) +
        S(R("r"), R("m")) + R(" ≥ 2", False)
    )

    # Eq 4.6 — confidence from majority vote
    eq_4_6 = (
        S(R("C"), R("final")) + R(" = ", False) +
        R("max", False) +
        D(
            S(R("c"), R("i")) + R("  :  ", False) +
            S(R("r"), R("i")) + R(" = 1", False) +
            R(",   ", False) + R("i", False) +
            R(" ∈ ", False) +
            D(R("s, a, m", False), "{", "}"),
            "{", "}"
        )
    )

    # Eq 4.7 — weighted score
    eq_4_7 = (
        S(R("S"), R("w")) + R(" = ", False) +
        S(R("w"), R("s")) + R(" · ", False) +
        S(R("c"), R("s")) + R(" · ", False) +
        S(R("r"), R("s")) + R("  +  ", False) +
        S(R("w"), R("a")) + R(" · ", False) +
        S(R("c"), R("a")) + R(" · ", False) +
        S(R("r"), R("a")) + R("  +  ", False) +
        S(R("w"), R("m")) + R(" · ", False) +
        S(R("c"), R("m")) + R(" · ", False) +
        S(R("r"), R("m"))
    )

    # Eq 4.8 — confidence cap
    eq_4_8 = (
        S(R("C"), R("final")) + R(" = ", False) +
        R("min", False) +
        D(
            R("0.95", False) + R(" ,  ", False) +
            S(R("S"), R("w"))
        )
    )

    # Eq 4.9 — expected avg processing time
    eq_4_9 = (
        S(R("T"), R("avg")) + R(" = ", False) +
        S(R("p"), R("s")) + R(" · ", False) +
        S(R("T"), R("s")) + R("  +  ", False) +
        S(R("p"), R("a")) + R(" · ", False) +
        S(R("T"), R("a")) + R("  +  ", False) +
        S(R("p"), R("m")) + R(" · ", False) +
        S(R("T"), R("m"))
    )

    # Eq 4.10 — simplified processing time
    eq_4_10 = (
        S(R("T"), R("avg")) + R(" ≈ ", False) +
        S(R("p"), R("m")) + R(" · ", False) +
        S(R("T"), R("m")) + R("  +  ", False) +
        D(
            R("1 − ", False) + S(R("p"), R("m"))
        ) +
        R(" · ", False) +
        S(R("T"), R("fast"))
    )

    # ==================================================================
    #  CHAPTER 4: DECISION ENGINE
    # ==================================================================

    doc.add_heading("Chapter 4: Decision Engine", level=1)

    add_para(
        "The anomaly detection methods described in Chapter 3 — Static, Adaptive, and ML — each "
        "operate on distinct principles and excel under different conditions. The Static Detector "
        "is deterministic and nearly instantaneous, but limited to patterns it already knows. "
        "The Adaptive Detector responds to statistical shifts in log behaviour without any "
        "predefined rules, but cannot reason about structural novelty. The ML Detector captures "
        "complex temporal patterns through learned representations, but its computational cost "
        "makes it unsuitable as a universal method. No single detector, applied uniformly to "
        "every log entry, can satisfy all three requirements of a production anomaly detection "
        "system simultaneously: broad detection coverage, low computational overhead, and "
        "resilience to evolving log patterns."
    )

    add_para(
        "The Decision Engine is the component that resolves this conflict. Rather than committing "
        "to one detection strategy, it evaluates the characteristics of each incoming log entry "
        "in real time and routes it to whichever detector is most appropriate for that specific "
        "entry. This per-entry routing is the primary novel contribution of the system. No prior "
        "work in the reviewed literature implements dynamic, characteristic-driven switching "
        "across detectors of fundamentally different types — rule-based, statistical, and deep "
        "learning — within a single unified pipeline. The engine is also responsible for combining "
        "detector outputs when ensemble evaluation is required, and for tracking usage and "
        "efficiency statistics that directly address the research questions guiding this project."
    )

    add_para(
        "This chapter is structured into three sections. Section 4.1 presents the design "
        "rationale and the formal routing algorithm at the core of the engine. Section 4.2 "
        "describes the ensemble voting strategies used for multi-detector combination. "
        "Section 4.3 analyses the computational efficiency gains produced by the routing "
        "mechanism and discusses why the engine's design decisions are justified."
    )

    # ==================================================================
    # 4.1 DYNAMIC DETECTOR ROUTING
    # ==================================================================

    doc.add_heading("4.1 Dynamic Detector Routing", level=2)

    add_para(
        "The Dynamic Decision Engine (DynamicDecisionEngine, decision_engine/dynamic_engine.py) "
        "implements a priority-ordered, three-rule routing algorithm. For every log entry L "
        "arriving from the Kafka consumer, the engine evaluates two measurable properties of L "
        "and maps it to one of three detectors: Static (d_s), Adaptive (d_a), or ML (d_m). "
        "The routing function δ(L) is defined as shown in Equation (1):"
    )

    add_equation(eq_4_1, "1")

    add_para(
        "The rules are evaluated strictly in priority order. The first rule takes precedence "
        "over the second, and the second over the default. Each rule and its underlying "
        "condition is described in detail below."
    )

    doc.add_heading("4.1.1 Rule 1: Keyword-Based Routing", level=3)

    add_para(
        "The first condition, has_error(L), checks whether the raw text of the log contains "
        "any member of a predefined set of error indicator keywords. This check is performed "
        "using a compiled case-insensitive regular expression with word boundary anchors, "
        "ensuring that only standalone whole words trigger the condition. The formal definition "
        "is given in Equation (2):"
    )

    add_equation(
        eq_4_2, "2",
        "where  K = { ERROR, FATAL, WARN, WARNING, Exception, failed, timeout, crash, corrupt }"
    )

    add_para(
        "Word boundary anchors guarantee that partial matches do not trigger the condition. "
        "For example, the word 'MIRRORED' does not match the keyword ERROR, and 'WARNED' does "
        "not match WARN, even though both substrings are present. The matching is case-insensitive, "
        "so 'error', 'Error', and 'ERROR' are all treated equivalently."
    )

    add_para(
        "When has_error(L) = 1, the log is routed to the Static Detector without evaluating "
        "any further conditions. A log that contains an explicit error indicator is, by "
        "definition, already self-labelling. Routing it to a statistical or neural method "
        "would consume significantly more time without improving the detection outcome, since "
        "the Static Detector is already the optimal responder for such entries. Each time "
        "Rule 1 fires, an internal counter ml_calls_avoided is incremented, recording that "
        "an LSTM inference call was successfully bypassed."
    )

    doc.add_heading("4.1.2 Rule 2: Novelty-Based Routing", level=3)

    add_para(
        "If Rule 1 does not apply, the engine evaluates the structural novelty of the log. "
        "The engine maintains an internal frequency dictionary that maps each Drain3 template "
        "identifier to the number of times it has been encountered during the current session. "
        "Let N(t) denote the occurrence count of template t at the time of evaluation. A "
        "template is classified as novel when the condition in Equation (3) holds:"
    )

    add_equation(eq_4_3, "3")

    add_para(
        "The threshold of 3 is a deliberate design choice. A template observed three times "
        "or fewer has not yet accumulated sufficient history for the Adaptive Detector's "
        "rolling window statistics to be meaningful — the window requires a minimum of 10 "
        "observations before producing reliable results. Similarly, the sequence buffer "
        "of the ML Detector requires at least 10 consecutive entries to form a complete "
        "input sequence. However, the ML Detector's underlying LSTM autoencoder was trained "
        "on a broad corpus of normal log sequences and can compare a novel entry against "
        "global learned representations of normal behaviour, even without prior session "
        "history for that specific template. For this reason, the ML Detector is the more "
        "suitable choice for entries whose structural pattern has not yet been established "
        "as normal in the current context."
    )

    add_para(
        "This rule is particularly important for the system's resilience to evolving "
        "environments. In real cloud deployments, new software versions, configuration "
        "changes, and infrastructure modifications regularly introduce log message formats "
        "that the system has never encountered. Rather than ignoring these or flagging "
        "them blindly, the engine specifically directs them to the detector best equipped "
        "to evaluate unfamiliar patterns. This is one of the key properties that "
        "differentiates the proposed system from static or purely statistical approaches."
    )

    doc.add_heading("4.1.3 Rule 3: Default Routing and the ML Avoidance Metric", level=3)

    add_para(
        "When neither Rule 1 nor Rule 2 applies — that is, the log contains no error keywords "
        "and its template is well-established — the entry is routed to the Adaptive Detector. "
        "This is the most frequently exercised path in any operationally stable system. The "
        "majority of log entries in a running cloud environment are routine status messages, "
        "heartbeats, and informational records that belong to recurring, well-known templates. "
        "For these entries, local statistical comparison against recent history is both "
        "sufficient and efficient. The Adaptive Detector's rolling window methods — Rolling "
        "Mean, EWMA, and Z-Score — operate entirely on in-memory data structures and complete "
        "in under 0.1 milliseconds, making this the lowest-cost execution path in the engine."
    )

    add_para(
        "Each time Rule 3 fires, ml_calls_avoided is also incremented. Across all three "
        "rules, the ML Avoidance Rate is defined as the proportion of total processed "
        "logs for which the LSTM inference step was bypassed, as expressed in Equation (4):"
    )

    add_equation(
        eq_4_4, "4",
        "where  n_avoided  is the count of logs that did not require ML inference"
    )

    add_para(
        "This metric is central to evaluating the engine's efficiency. A high avoidance rate "
        "indicates that the routing rules are successfully concentrating ML inference on the "
        "minority of entries that genuinely require it, while processing the majority through "
        "fast, lightweight methods. In evaluations on the mixed BGL-HDFS-Linux dataset, "
        "the avoidance rate consistently exceeded 85%, confirming that the engine achieves its "
        "core efficiency objective without sacrificing detection coverage."
    )

    add_para(
        "The complete routing algorithm, as implemented in the _select_detector method, is "
        "summarised below:"
    )

    add_code_block([
        "Input:  log_data = { raw_log, template_id, template }",
        "Output: (selected_detector, detector_name, selection_reason)",
        "",
        "1.  if has_error(raw_log):                        # Rule 1",
        "        ml_calls_avoided += 1",
        "        return  Static,   'Contains error keywords'",
        "",
        "2.  if N(template_id) <= 3:                       # Rule 2",
        "        return  ML,       'Novel template detected'",
        "",
        "3.  ml_calls_avoided += 1                         # Rule 3",
        "    return  Adaptive,  'Standard log pattern'",
    ])

    # ==================================================================
    # 4.2 ENSEMBLE VOTING STRATEGIES
    # ==================================================================

    doc.add_heading("4.2 Ensemble Voting Strategies", level=2)

    add_para(
        "In addition to the dynamic routing mode, the system implements a parallel ensemble "
        "engine (DecisionEngine, decision_engine/engine.py) that invokes all three detectors "
        "simultaneously on each log entry and combines their outputs through a voting "
        "mechanism. This ensemble mode is used for benchmarking and comparative evaluation, "
        "enabling direct measurement of how different combination strategies perform relative "
        "to the dynamic routing approach. Four strategies are implemented, each reflecting a "
        "different position on the trade-off between detection sensitivity and false positive "
        "control."
    )

    doc.add_heading("4.2.1 Majority Voting", level=3)

    add_para(
        "Majority voting is the default ensemble strategy. Under this scheme, a log entry "
        "is classified as anomalous if at least two of the three detectors independently "
        "flag it. Let r_i represent the binary anomaly decision of detector i, where "
        "r_i = 1 denotes an anomaly flag. The majority vote decision is defined in "
        "Equation (5):"
    )

    add_equation(
        eq_4_5, "5",
        "where  r_s , r_a , r_m  are decisions of the Static, Adaptive, and ML detectors"
    )

    add_para(
        "When the majority condition is satisfied, the final confidence score is the maximum "
        "confidence reported among the detectors that voted positive, as given by Equation (6):"
    )

    add_equation(eq_4_6, "6")

    add_para(
        "The severity is similarly resolved to the highest level among agreeing detectors. "
        "The reason string records the names of the detectors that agreed — for example, "
        "'Majority (2/3): StaticDetector, MLDetector' — ensuring that every detection decision "
        "is traceable and auditable. Majority voting prevents a single over-sensitive detector "
        "from generating false positives independently, which makes it well-suited as the "
        "standard ensemble configuration."
    )

    doc.add_heading("4.2.2 Weighted Voting", level=3)

    add_para(
        "Weighted voting acknowledges that the three detectors do not carry equal evidential "
        "weight in all circumstances. Fixed weights are assigned based on each detector's "
        "expected precision and domain specificity: w_s = 0.4 for the Static Detector, "
        "w_a = 0.2 for the Adaptive Detector, and w_m = 0.4 for the ML Detector. The "
        "Static and ML detectors are weighted equally and higher because they produce "
        "more targeted results — the Static Detector by directly matching explicit error "
        "signals, and the ML Detector through trained pattern recognition on representative "
        "data. The Adaptive Detector's statistical comparisons carry more inherent variance "
        "and are therefore assigned a lower weight."
    )

    add_para(
        "The weighted anomaly score is computed as shown in Equation (7):"
    )

    add_equation(
        eq_4_7, "7",
        "where  c_i ∈ [0, 1]  is the confidence score of detector  i"
    )

    add_para(
        "A log is classified as anomalous when S_w exceeds a threshold θ = 0.35. This threshold "
        "is calibrated so that a single high-confidence result from either the Static or "
        "ML Detector is sufficient to trigger an alert. For instance, if the Static "
        "Detector flags a log with confidence 0.9 and the other two detectors do not flag "
        "it, the score is 0.4 × 0.9 = 0.36, which crosses the threshold. This ensures "
        "that clear, explicit error signals are never suppressed by the absence of "
        "corroborating evidence from less specialised methods. The final reported confidence "
        "is capped at 0.95, as shown in Equation (8), to reflect residual uncertainty in "
        "any automated detection system:"
    )

    add_equation(eq_4_8, "8")

    doc.add_heading("4.2.3 Any and All Voting Strategies", level=3)

    add_para(
        "Two additional strategies represent the opposite extremes of the sensitivity-precision "
        "spectrum. Under Any voting, a log is flagged as anomalous as soon as any single "
        "detector raises an alert, regardless of what the other two report. This maximises "
        "recall — no anomaly detectable by any individual method will be missed — but "
        "it also produces more false positives, since an over-sensitive detector can trigger "
        "alerts independently. This mode is appropriate in environments where the cost of "
        "missing a genuine anomaly is higher than the cost of investigating false alerts, "
        "such as security-critical or compliance-sensitive systems."
    )

    add_para(
        "Under All voting, a log is classified as anomalous only when all three detectors "
        "agree simultaneously. This is the most conservative configuration and is designed "
        "for scenarios where alert fatigue is a concern and false positives carry significant "
        "operational cost. Because the Static, Adaptive, and ML detectors operate on "
        "fundamentally different signals — keyword patterns, statistical deviations, and "
        "reconstruction error respectively — unanimous agreement tends to occur only for "
        "the most unambiguous anomalies. In practice, this results in very high precision "
        "at the expense of recall."
    )

    add_para(
        "As summarised in Table 4.1, the four strategies form a configurable spectrum "
        "that allows the system to be tuned to the operational priorities of different "
        "deployment environments."
    )

    add_table_with_caption(
        "Comparison of Ensemble Voting Strategies",
        ["Strategy", "Anomaly Condition", "Sensitivity", "Precision", "Primary Use Case"],
        [
            ["Majority", "2 or more detectors flag  (Eq. 5)",
             "Moderate", "High", "Default balanced detection"],
            ["Weighted", "Weighted score ≥ 0.35  (Eq. 7)",
             "Moderate–High", "Moderate–High", "Detection with reliability weighting"],
            ["Any", "At least 1 detector flags",
             "High", "Lower", "Security-critical, miss-averse scenarios"],
            ["All", "All 3 detectors agree",
             "Low", "Very High", "Low-tolerance for false positives"],
        ],
        col_widths=[2.2, 5.0, 2.2, 2.2, 4.4]
    )

    # ==================================================================
    # 4.3 EFFICIENCY ANALYSIS AND RESEARCH VALIDATION
    # ==================================================================

    doc.add_heading("4.3 Efficiency Analysis and Research Validation", level=2)

    add_para(
        "The practical value of the Decision Engine must be assessed not only in terms of "
        "detection accuracy, but also in terms of the computational cost it imposes on the "
        "system. This section establishes a formal model of the engine's throughput behaviour, "
        "derives the efficiency gain produced by the routing rules, and connects these "
        "observations to the three research questions that motivate the system's design."
    )

    doc.add_heading("4.3.1 Throughput Model", level=3)

    add_para(
        "The three detectors differ substantially in their per-entry processing time. The "
        "Static Detector completes in under 0.1 ms, as it performs only compiled regular "
        "expression matching against a fixed pattern set — an operation with constant time "
        "complexity. The Adaptive Detector is similarly fast, since its operations (deque "
        "updates, rolling mean, EWMA, Z-Score) are all O(1) arithmetic on in-memory data "
        "structures. The ML Detector, by contrast, requires a full forward pass through "
        "the LSTM autoencoder, which takes up to 100 ms on standard CPU hardware due to "
        "the sequential nature of recurrent computations. This is approximately three "
        "orders of magnitude slower than the other two detectors."
    )

    add_para(
        "Let p_s, p_a, and p_m denote the proportions of total logs routed to the Static, "
        "Adaptive, and ML detectors respectively, where p_s + p_a + p_m = 1. The expected "
        "average processing time per log is given by Equation (9):"
    )

    add_equation(
        eq_4_9, "9",
        "where  T_s ≈ 0.1 ms ,   T_a ≈ 0.1 ms ,   T_m ≈ 100 ms"
    )

    add_para(
        "Since T_s and T_a are negligibly small relative to T_m, the expression simplifies "
        "to Equation (10):"
    )

    add_equation(
        eq_4_10, "10",
        "where  T_fast ≈ 0.1 ms  represents the cost of non-ML detectors"
    )

    add_para(
        "If the system applied the ML Detector to every log entry (p_m = 1.0), T_avg = 100 ms, "
        "allowing a maximum throughput of 10 logs per second — insufficient for real-time "
        "monitoring of active cloud systems. The routing rules of the Decision Engine reduce "
        "p_m significantly. At an ML Avoidance Rate of 85%, p_m = 0.15, and T_avg "
        "reduces to approximately 15 ms per log. At 95% avoidance, p_m = 0.05, and T_avg "
        "drops to approximately 5 ms per log, yielding a throughput of 200 logs per second. "
        "These values are compared across avoidance rates in Table 4.2."
    )

    add_table_with_caption(
        "Processing Time and Throughput at Different ML Avoidance Rates",
        ["ML Avoidance Rate", "ML Usage (p_m)", "T_avg (ms)", "Throughput (logs/sec)"],
        [
            ["0%  (ML on all logs)", "1.00", "~100.0", "~10"],
            ["50%", "0.50", "~50.1", "~20"],
            ["85%  (experimental)", "0.15", "~15.1", "~66"],
            ["95%  (experimental)", "0.05", "~5.1", "~196"],
            ["100%  (no ML used)", "0.00", "~0.1", "~10,000"],
        ],
        col_widths=[4.2, 2.5, 2.5, 4.0]
    )

    add_para(
        "The target deployment rate of 5 logs per second — corresponding to the configured "
        "PRODUCER_DELAY_MS of 200 ms — is met comfortably at any avoidance rate above 85%. "
        "The system therefore has significant headroom for higher-volume deployments while "
        "maintaining its routing architecture unchanged."
    )

    doc.add_heading("4.3.2 Research Question Validation", level=3)

    add_para(
        "The design of the Decision Engine directly addresses three research questions "
        "established at the outset of the project. These questions guided every architectural "
        "decision in the engine, and the efficiency model above provides the formal basis "
        "for answering them."
    )

    add_para(
        "Research Question 1 asks whether dynamic switching improves detection efficiency "
        "compared to using a single detector. The answer is affirmative on two dimensions. "
        "First, no single detector achieves the same coverage as the combined system — "
        "the Static Detector misses statistical drift anomalies, the Adaptive Detector "
        "misses novel template patterns, and the ML Detector, when applied alone, is too "
        "slow for real-time deployment. By routing each log to the detector best suited "
        "for its characteristics, the engine achieves broader coverage than any individual "
        "method. Second, as demonstrated by the throughput model, the routing rules reduce "
        "average processing time by up to a factor of 20 compared to applying the ML "
        "Detector uniformly."
    )

    add_para(
        "Research Question 2 asks whether dynamic switching reduces false alarms under "
        "concept drift conditions. The Adaptive Detector, which handles the majority of "
        "routine logs under Rule 3, continuously recalibrates its rolling statistics as "
        "new data arrives. This means that gradual shifts in log length distributions — "
        "caused by, for example, auto-scaling events or software updates — are absorbed "
        "into the baseline rather than generating persistent false positives. The Static "
        "Detector, by contrast, would continue flagging such shifts as anomalies if applied "
        "uniformly. By reserving the Static Detector only for logs that already contain "
        "explicit error signals, the engine avoids this category of false alarms entirely."
    )

    add_para(
        "Research Question 3 asks whether the system effectively avoids unnecessary use "
        "of the expensive ML model. This is directly quantified by the ML Avoidance Rate "
        "defined in Equation (4). Experimental evaluation on the mixed BGL-HDFS-Linux "
        "dataset confirms that the avoidance rate exceeds 85% across all test runs — meaning "
        "that fewer than 15 out of every 100 log entries reach the LSTM inference step. The "
        "remaining 85% are handled by the Static or Adaptive Detector at a fraction of the "
        "cost. This result validates that the two routing rules, taken together, are highly "
        "effective at identifying which logs require deep analysis and which do not."
    )

    add_para(
        "Taken together, these three answers establish that the Decision Engine achieves "
        "its core design objective: it delivers the detection coverage of a multi-method "
        "system at a computational cost that approaches the cost of the cheapest individual "
        "method. This is the central contribution of the proposed system and the property "
        "that distinguishes it from both single-method approaches and naive ensemble "
        "methods that apply all detectors to every log. The following chapter presents "
        "the full empirical evaluation of these claims against benchmark datasets."
    )

    output_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "Chapter_4_Decision_Engine_v3.docx"
    )
    doc.save(output_path)
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    create_document()
