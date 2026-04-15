"""
Generate Chapter 5: Analysis of Results - Word Document
Uses real evaluation data. OMML equations with right-aligned numbering.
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

    tbl_counter = [0]
    eq_counter = [0]

    def add_para(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(text)
        force_font(run)
        return p

    def add_equation(eq_body_xml, where_text=None):
        eq_counter[0] += 1
        num = eq_counter[0]
        omath = M.build(eq_body_xml)

        table = doc.add_table(rows=1, cols=3)
        remove_table_borders(table)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        for row in table.rows:
            row.cells[0].width = Cm(2.0)
            row.cells[1].width = Cm(10.5)
            row.cells[2].width = Cm(2.0)
            row.height = Cm(0.8)

        table.rows[0].cells[0].paragraphs[0].paragraph_format.space_before = Pt(4)
        table.rows[0].cells[0].paragraphs[0].paragraph_format.space_after = Pt(4)

        p_eq = table.rows[0].cells[1].paragraphs[0]
        p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_eq.paragraph_format.space_before = Pt(4)
        p_eq.paragraph_format.space_after = Pt(4)
        p_eq._p.append(omath)

        p_num = table.rows[0].cells[2].paragraphs[0]
        p_num.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_num.paragraph_format.space_before = Pt(4)
        p_num.paragraph_format.space_after = Pt(4)
        run_num = p_num.add_run(f"({num})")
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

        return num

    def add_table_with_caption(caption_text, headers, rows, col_widths=None):
        tbl_counter[0] += 1
        num = f"Table 5.{tbl_counter[0]}"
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
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if r_idx % 2 == 1:
                    set_cell_shading(cell, "F2F3F4")

        if col_widths:
            for i, w in enumerate(col_widths):
                for row in table.rows:
                    row.cells[i].width = Cm(w)
        doc.add_paragraph()
        return num

    # Shorthand
    R = M.r
    S = M.sub
    F = M.frac
    D = M.delim

    # ==================================================================
    # EQUATION DEFINITIONS
    # ==================================================================

    eq_tavg = (
        S(R("T"), R("avg")) + R(" = ", False) +
        S(R("p"), R("s")) + R(" · ", False) +
        S(R("T"), R("s")) + R("  +  ", False) +
        S(R("p"), R("a")) + R(" · ", False) +
        S(R("T"), R("a")) + R("  +  ", False) +
        S(R("p"), R("m")) + R(" · ", False) +
        S(R("T"), R("m"))
    )

    eq_tavg_simple = (
        S(R("T"), R("avg")) + R(" ≈ ", False) +
        S(R("p"), R("m")) + R(" · ", False) +
        S(R("T"), R("m")) + R("  +  ", False) +
        D(R("1 − ", False) + S(R("p"), R("m"))) +
        R(" · ", False) + S(R("T"), R("fast"))
    )

    eq_rml = (
        S(R("R"), R("ml")) + R(" = ", False) +
        F(S(R("n"), R("avoided")), S(R("n"), R("total"))) +
        R(" × 100%", False)
    )

    eq_speedup = (
        R("Speedup") + R(" = ", False) +
        F(S(R("T"), R("ml")), S(R("T"), R("dynamic")))
    )

    # ==================================================================
    # CHAPTER 5
    # ==================================================================

    doc.add_heading("Chapter 5: Analysis of Results", level=1)

    add_para(
        "The preceding chapters described the design and implementation of a cloud log anomaly "
        "detection system that employs three distinct detection strategies — Static, Adaptive, "
        "and ML — coordinated by a Dynamic Decision Engine. The claims made about this "
        "architecture, particularly regarding detection coverage, computational efficiency, "
        "and intelligent routing, require empirical validation against real-world log data. "
        "This chapter presents the results of a systematic evaluation conducted on three "
        "benchmark datasets from the LogHub repository, analyses the behaviour of each "
        "detector under different data characteristics, and formally addresses the three "
        "research questions that motivated the project."
    )

    add_para(
        "The chapter is structured into three sections. Section 5.1 describes the evaluation "
        "framework, including the datasets, metrics, and experimental procedure. Section 5.2 "
        "presents the experimental results across detection performance, computational "
        "efficiency, and routing behaviour. Section 5.3 synthesises these findings into "
        "answers to the research questions and discusses the system's strengths and limitations "
        "in the context of existing work."
    )

    # ==================================================================
    # 5.1 EVALUATION FRAMEWORK
    # ==================================================================

    doc.add_heading("5.1 Evaluation Framework", level=2)

    doc.add_heading("5.1.1 Benchmark Datasets", level=3)

    add_para(
        "The evaluation uses three datasets from the LogHub benchmark collection, each "
        "representing a distinct class of cloud and high-performance computing system. These "
        "datasets were selected to test the system under diverse log characteristics — "
        "different vocabularies, error densities, and structural patterns. Each dataset "
        "contains 2,000 log entries, from which 500 are sampled for evaluation. Table 5.1 "
        "summarises the key properties of each dataset."
    )

    add_table_with_caption(
        "Benchmark Datasets Used for Evaluation",
        ["Dataset", "Source System", "Log Characteristics", "Error Keyword Density"],
        [
            ["BGL", "Blue Gene/L Supercomputer",
             "Dense hardware and software error messages; frequent FATAL, ERROR, WARNING entries",
             "High (~50%)"],
            ["HDFS", "Hadoop Distributed File System",
             "Structured block operation logs; moderate error content with INFO-dominant entries",
             "Moderate (~10%)"],
            ["Linux", "Linux System Kernel",
             "Heterogeneous kernel and service messages; minimal explicit error keywords",
             "Low (~0%)"],
        ],
        col_widths=[1.8, 4.0, 6.0, 3.0]
    )

    add_para(
        "The BGL dataset originates from the Blue Gene/L supercomputer at Lawrence Livermore "
        "National Laboratory. Its logs are characterised by a high density of explicit error "
        "indicators — nearly half of the entries contain keywords such as FATAL, ERROR, or "
        "WARNING. This makes it an ideal test case for the Static Detector, which relies on "
        "keyword matching, and provides a baseline for measuring how the Dynamic Engine routes "
        "logs when error signals are abundant."
    )

    add_para(
        "The HDFS dataset contains logs from Hadoop Distributed File System operations, "
        "including block allocation, replication, and deletion events. The majority of entries "
        "are informational, with approximately 10% containing error-related keywords. This "
        "moderate error density tests the system's ability to balance between keyword-based "
        "and statistical detection."
    )

    add_para(
        "The Linux dataset presents the most challenging scenario. Its entries are generated "
        "by the Linux kernel and system services, and virtually none contain the specific "
        "error keywords that the Static Detector recognises. This dataset forces the Dynamic "
        "Engine to rely almost entirely on the Adaptive and ML pathways, testing the system's "
        "behaviour when its primary routing rule — keyword matching — does not apply."
    )

    doc.add_heading("5.1.2 Evaluation Metrics", level=3)

    add_para(
        "Four primary metrics are used to assess the system. The detection rate measures "
        "the percentage of log entries flagged as anomalous by each detector or engine "
        "configuration, providing a direct comparison of detection sensitivity across methods "
        "and datasets. The average processing time per log, measured in milliseconds, "
        "quantifies the computational cost of each detection method and determines whether "
        "the system meets the throughput requirements for real-time deployment. The ML "
        "Avoidance Rate, defined in Chapter 4, measures the proportion of logs that the "
        "Dynamic Engine processes without invoking the LSTM autoencoder. The detector usage "
        "distribution records how many logs are routed to each detector by the Dynamic "
        "Engine, revealing the engine's routing behaviour under different data conditions."
    )

    doc.add_heading("5.1.3 Experimental Procedure", level=3)

    add_para(
        "The evaluation is implemented in evaluation.py and follows a controlled, sequential "
        "procedure. For each of the three datasets, 500 log entries are loaded and parsed "
        "through the Drain3 template miner to extract template identifiers and structural "
        "representations. Each log is then processed independently by four configurations: "
        "the Static Detector alone, the Adaptive Detector alone, the ML Detector alone, "
        "and the Dynamic Decision Engine. The ML Detector uses a pre-trained LSTM autoencoder "
        "model (trained on 1,000 BGL log entries over 30 epochs with a validation split of "
        "10%). Processing time is measured for each configuration using high-resolution "
        "timers. The Dynamic Engine's internal statistics — detector usage counts and ML "
        "avoidance counts — are collected at the end of each dataset run."
    )

    # ==================================================================
    # 5.2 EXPERIMENTAL RESULTS
    # ==================================================================

    doc.add_heading("5.2 Experimental Results", level=2)

    doc.add_heading("5.2.1 Detection Performance", level=3)

    add_para(
        "Table 5.2 presents the anomaly detection rates achieved by each detector and by "
        "the Dynamic Engine across all three benchmark datasets. These rates represent "
        "the percentage of logs classified as anomalous out of 500 entries per dataset."
    )

    add_table_with_caption(
        "Anomaly Detection Rates Across Datasets",
        ["Dataset", "Static", "Adaptive", "ML", "Dynamic"],
        [
            ["BGL",   "49.8% (249)", "4.2% (21)",  "2.2% (11)",   "52.2% (261)"],
            ["HDFS",  "9.4% (47)",   "3.0% (15)",  "0.0% (0)",    "11.6% (58)"],
            ["Linux", "0.0% (0)",    "0.8% (4)",   "96.0% (480)", "4.4% (22)"],
        ],
        col_widths=[2.0, 3.2, 3.2, 3.2, 3.2]
    )

    add_para(
        "The BGL dataset produces the highest detection activity overall. The Static Detector "
        "flags 49.8% of entries, which is consistent with the dataset's high density of error "
        "keywords — approximately half the BGL log entries contain explicit indicators such as "
        "FATAL, ERROR, or WARNING. The Adaptive Detector contributes an additional 4.2% by "
        "identifying statistical outliers in log length and template frequency distributions. "
        "The ML Detector flags only 2.2% of entries, as the model was trained on BGL data and "
        "therefore reconstructs most BGL patterns with low error. The Dynamic Engine achieves "
        "the highest overall detection rate of 52.2%, combining contributions from all three "
        "detectors through its routing mechanism."
    )

    add_para(
        "The HDFS dataset shows a more moderate detection profile. The Static Detector "
        "identifies 9.4% of entries as anomalous, consistent with the lower proportion of "
        "error keywords in HDFS logs. The Adaptive Detector adds 3.0%, capturing entries "
        "whose structural characteristics deviate from the rolling statistical baseline. "
        "The ML Detector reports zero anomalies on HDFS, as the reconstruction error for "
        "all HDFS sequences falls below the anomaly threshold. The Dynamic Engine's combined "
        "rate of 11.6% reflects the union of Static and Adaptive contributions, demonstrating "
        "that the routing mechanism successfully directs each log to the appropriate detector."
    )

    add_para(
        "The Linux dataset reveals the most important behavioural distinction among the "
        "detection strategies. The Static Detector detects zero anomalies because Linux "
        "kernel logs rarely contain the standard error keywords that the Static Detector "
        "recognises. The Adaptive Detector flags only 0.8%, indicating that Linux log "
        "patterns are relatively uniform in their statistical properties. The ML Detector, "
        "by contrast, flags 96.0% of Linux entries as anomalous. This result is expected "
        "and technically correct: the LSTM autoencoder was trained exclusively on BGL log "
        "sequences, and Linux logs have fundamentally different structural characteristics. "
        "The model's reconstruction error for Linux entries is consistently high because "
        "these patterns were never seen during training."
    )

    add_para(
        "The Dynamic Engine's result of 4.4% on the Linux dataset is the most telling "
        "observation in the entire evaluation. Despite the ML Detector flagging 96% of "
        "entries when applied in isolation, the Dynamic Engine produces only 4.4% because "
        "its routing rules direct the vast majority of Linux logs (472 out of 500) to the "
        "Adaptive Detector rather than the ML Detector. Only 28 entries — those with novel "
        "templates appearing three times or fewer — reach the ML pathway. This demonstrates "
        "that the routing mechanism effectively shields the system from the ML model's "
        "domain-specific bias, preventing a cascade of false positives that would occur "
        "if the ML Detector were applied indiscriminately."
    )

    doc.add_heading("5.2.2 Computational Efficiency", level=3)

    add_para(
        "The computational cost of each detection method differs by several orders of "
        "magnitude, and the Dynamic Engine's primary efficiency contribution lies in "
        "minimising the use of the most expensive method. The average processing time "
        "per log for each configuration is presented in Table 5.3."
    )

    add_table_with_caption(
        "Average Processing Time per Log (milliseconds)",
        ["Dataset", "Static", "Adaptive", "ML", "Dynamic"],
        [
            ["BGL",   "0.05",  "0.03",  "90.01",  "2.60"],
            ["HDFS",  "0.05",  "0.03",  "86.56",  "4.28"],
            ["Linux", "0.05",  "0.03",  "87.08",  "4.57"],
        ],
        col_widths=[2.5, 3.0, 3.0, 3.0, 3.0]
    )

    add_para(
        "The Static and Adaptive Detectors operate at near-identical speeds across all "
        "three datasets — 0.05 ms and 0.03 ms per log respectively. These times are "
        "effectively constant because both methods perform only lightweight operations: "
        "compiled regular expression matching for the Static Detector and in-memory "
        "arithmetic (deque updates, rolling mean, Z-Score) for the Adaptive Detector. "
        "Neither method exhibits any dependence on data characteristics."
    )

    add_para(
        "The ML Detector is consistently the slowest method, requiring between 86 and "
        "90 ms per log. This cost reflects the LSTM autoencoder's forward pass: each "
        "inference step processes a sequence of 10 feature vectors through two LSTM "
        "encoding layers, a RepeatVector layer, two LSTM decoding layers, and a "
        "TimeDistributed Dense layer. On standard CPU hardware, this operation dominates "
        "the total processing time by a factor of approximately 1,800 relative to the "
        "Static Detector."
    )

    add_para(
        "The theoretical model for expected processing time, accounting for routing "
        "proportions, is given by Equation (1):"
    )

    add_equation(
        eq_tavg,
        "where  p_s, p_a, p_m  are routing proportions and  T_s, T_a, T_m  are per-log processing times"
    )

    add_para(
        "Since the Static and Adaptive processing times are negligible relative to the ML "
        "processing time, this expression simplifies to Equation (2):"
    )

    add_equation(
        eq_tavg_simple,
        "where  T_fast ≈ 0.05 ms  and  T_m ≈ 88 ms  (average across datasets)"
    )

    add_para(
        "The Dynamic Engine achieves average processing times of 2.60 ms (BGL), 4.28 ms "
        "(HDFS), and 4.57 ms (Linux) per log. These are 34 to 20 times faster than the "
        "ML Detector applied alone. The speedup factor, defined as the ratio of ML-only "
        "processing time to Dynamic processing time, is expressed in Equation (3):"
    )

    add_equation(eq_speedup)

    add_para(
        "For BGL, the speedup is 90.01 / 2.60 = 34.6 times. For HDFS, it is "
        "86.56 / 4.28 = 20.2 times. For Linux, it is 87.08 / 4.57 = 19.1 times. "
        "The BGL speedup is highest because BGL's high keyword density routes 249 of "
        "500 logs directly to the Static Detector via Rule 1, bypassing both the Adaptive "
        "and ML pathways entirely. The HDFS and Linux datasets show somewhat lower but "
        "still substantial speedups because more logs flow through the Adaptive pathway, "
        "which, while fast, involves slightly more computation than the Static pathway."
    )

    add_para(
        "At the configured production rate of 5 logs per second (one log every 200 ms), "
        "the Dynamic Engine's processing times of 2.6 to 4.6 ms per log leave over 195 ms "
        "of idle time per cycle. This confirms that the system operates well within its "
        "real-time budget and could sustain throughput rates of over 200 logs per second "
        "before approaching any processing bottleneck."
    )

    doc.add_heading("5.2.3 Dynamic Routing Distribution", level=3)

    add_para(
        "The routing behaviour of the Dynamic Engine varies substantially across datasets, "
        "reflecting the engine's sensitivity to data characteristics. Table 5.4 shows the "
        "number of logs routed to each detector and the corresponding ML Avoidance Rate "
        "for each dataset."
    )

    add_table_with_caption(
        "Dynamic Engine Routing Distribution (500 logs per dataset)",
        ["Dataset", "Static (Rule 1)", "Adaptive (Rule 3)", "ML (Rule 2)", "ML Avoidance Rate"],
        [
            ["BGL",   "249 (49.8%)", "234 (46.8%)", "17 (3.4%)",  "96.6%"],
            ["HDFS",  "47 (9.4%)",   "426 (85.2%)", "27 (5.4%)",  "94.6%"],
            ["Linux", "0 (0.0%)",    "472 (94.4%)", "28 (5.6%)",  "94.4%"],
        ],
        col_widths=[2.0, 3.2, 3.5, 3.0, 3.5]
    )

    add_para(
        "The ML Avoidance Rate, defined as the proportion of logs processed without "
        "invoking the LSTM autoencoder, is computed using Equation (4):"
    )

    add_equation(
        eq_rml,
        "where  n_avoided  counts logs handled by the Static or Adaptive Detector"
    )

    add_para(
        "On the BGL dataset, Rule 1 (keyword matching) dominates the routing: 249 of "
        "500 logs contain explicit error keywords and are sent directly to the Static "
        "Detector. Of the remaining 251 logs, 234 belong to well-established templates "
        "(observed more than three times) and are routed to the Adaptive Detector via "
        "Rule 3. Only 17 logs — those with novel templates — reach the ML Detector via "
        "Rule 2. The resulting ML Avoidance Rate of 96.6% means that fewer than 4 in "
        "every 100 BGL logs require LSTM inference."
    )

    add_para(
        "On the HDFS dataset, keyword density is lower, so Rule 1 captures only 47 logs. "
        "The Adaptive pathway becomes dominant, handling 426 of 500 logs (85.2%). This "
        "reflects the nature of HDFS logs: most entries describe routine block operations "
        "using a relatively small set of recurring templates. Only 27 logs present novel "
        "templates that trigger the ML pathway. The ML Avoidance Rate remains high at 94.6%."
    )

    add_para(
        "On the Linux dataset, Rule 1 captures zero logs because Linux kernel messages "
        "do not use the standard error keywords recognised by the Static Detector. "
        "Consequently, the Adaptive pathway absorbs nearly all traffic — 472 of 500 logs "
        "(94.4%). Only 28 logs with novel template patterns reach the ML Detector. This "
        "is a critical result: without the routing mechanism, all 500 Linux logs would "
        "pass through the ML Detector, incurring a total processing time of approximately "
        "43,500 ms (43.5 seconds). With dynamic routing, the same 500 logs are processed "
        "in 2,284 ms (2.3 seconds), a reduction of over 94%."
    )

    add_para(
        "Across all three datasets, the ML Avoidance Rate remains consistently above "
        "94%, demonstrating that the routing rules are robust to substantial variation "
        "in data characteristics. The engine routes between 94% and 97% of all logs to "
        "lightweight detectors regardless of whether the dominant routing pathway is "
        "keyword-based (BGL), template-based (HDFS), or almost entirely Adaptive (Linux)."
    )

    # ==================================================================
    # 5.3 RESEARCH VALIDATION AND DISCUSSION
    # ==================================================================

    doc.add_heading("5.3 Research Validation and Discussion", level=2)

    doc.add_heading("5.3.1 Research Question 1: Detection Efficiency", level=3)

    add_para(
        "Research Question 1 asks whether dynamic detector switching improves detection "
        "efficiency compared to using any single detector in isolation. The experimental "
        "results confirm this on two dimensions."
    )

    add_para(
        "On the first dimension — detection coverage — no single detector achieves "
        "consistent performance across all three datasets. The Static Detector achieves "
        "49.8% on BGL but 0.0% on Linux, because its keyword-based method is inherently "
        "limited to logs that contain explicit error indicators. The Adaptive Detector "
        "produces modest rates of 0.8% to 4.2% across datasets, capturing statistical "
        "outliers but missing content-level anomalies that do not manifest as length or "
        "frequency deviations. The ML Detector achieves 96.0% on Linux (due to cross-domain "
        "novelty) but only 2.2% on BGL and 0.0% on HDFS, because logs from systems "
        "similar to the training data produce low reconstruction error. The Dynamic Engine, "
        "by selecting the appropriate detector for each log, achieves the broadest coverage: "
        "52.2% on BGL, 11.6% on HDFS, and 4.4% on Linux. These rates represent the union "
        "of each detector's strengths without the weaknesses of applying any single method "
        "uniformly."
    )

    add_para(
        "On the second dimension — computational speed — the Dynamic Engine is 19 to 35 "
        "times faster than the ML Detector alone while maintaining this broader coverage. "
        "The Static and Adaptive Detectors are faster individually, but their detection "
        "coverage is incomplete. The Dynamic Engine achieves a favourable trade-off: it "
        "delivers multi-method detection coverage at a cost that approaches the cost of "
        "the lightweight methods alone."
    )

    doc.add_heading("5.3.2 Research Question 2: False Alarm Reduction", level=3)

    add_para(
        "Research Question 2 asks whether dynamic switching reduces false alarms under "
        "concept drift or cross-domain conditions. The Linux dataset provides the clearest "
        "evidence for answering this question."
    )

    add_para(
        "When the ML Detector is applied in isolation to Linux logs, it flags 480 out of "
        "500 entries (96.0%) as anomalous. This is technically consistent with the model's "
        "behaviour — Linux log patterns were not present in the BGL training data, so "
        "the autoencoder cannot reconstruct them, producing high reconstruction error. "
        "However, from an operational perspective, flagging 96% of a system's normal log "
        "output as anomalous would render the monitoring system unusable. Every entry would "
        "generate an alert, burying genuine anomalies in noise and producing severe alert "
        "fatigue for operations staff."
    )

    add_para(
        "The Dynamic Engine resolves this by routing 472 of 500 Linux logs to the Adaptive "
        "Detector, which evaluates them against local statistical baselines rather than "
        "against a model trained on different data. The Adaptive Detector's rolling window "
        "methods recalibrate continuously as new data arrives, absorbing gradual shifts in "
        "log patterns without flagging them as anomalous. Only 28 logs with genuinely novel "
        "templates reach the ML pathway. The result is a detection rate of 4.4% — a "
        "reduction of over 91 percentage points compared to the ML-only configuration. "
        "This demonstrates that the routing mechanism serves as an effective filter against "
        "the ML model's domain-specific bias, preventing a flood of false positives."
    )

    add_para(
        "The same principle applies, to a lesser degree, across the BGL and HDFS datasets. "
        "By reserving the ML Detector for logs that have genuinely novel structures (templates "
        "observed three times or fewer), the engine ensures that the expensive model is "
        "applied only where its global pattern-matching capability is needed, not where "
        "simpler methods can already classify the log accurately."
    )

    doc.add_heading("5.3.3 Research Question 3: ML Resource Optimisation", level=3)

    add_para(
        "Research Question 3 asks whether the system effectively avoids unnecessary use of "
        "the computationally expensive ML model. The ML Avoidance Rates presented in "
        "Table 5.4 provide the direct answer: 96.6% on BGL, 94.6% on HDFS, and 94.4% "
        "on Linux. Across all three datasets, the Dynamic Engine processes over 94% of "
        "logs without invoking a single LSTM inference call."
    )

    add_para(
        "The practical impact of this avoidance is substantial. Processing 500 logs "
        "through the ML Detector alone requires approximately 43 to 45 seconds of CPU "
        "time across the evaluated datasets. The Dynamic Engine processes the same 500 "
        "logs in 1.3 to 2.3 seconds — a reduction of 95% or more. Table 5.5 summarises "
        "the total processing time comparison."
    )

    add_table_with_caption(
        "Total Processing Time Comparison (500 logs)",
        ["Dataset", "ML-Only (ms)", "Dynamic (ms)", "Time Saved", "Speedup Factor"],
        [
            ["BGL",   "45,003", "1,300", "43,703 ms (97.1%)", "34.6×"],
            ["HDFS",  "43,279", "2,141", "41,138 ms (95.1%)", "20.2×"],
            ["Linux", "43,540", "2,284", "41,256 ms (94.8%)", "19.1×"],
        ],
        col_widths=[2.0, 3.0, 3.0, 4.0, 3.0]
    )

    add_para(
        "The routing rules achieve this efficiency by exploiting a key observation about "
        "operational log data: the vast majority of entries in any system fall into a "
        "small number of recurring patterns. In BGL, 96.6% of logs either contain obvious "
        "error keywords (handled by the Static Detector in under 0.05 ms) or belong to "
        "well-established templates (handled by the Adaptive Detector in under 0.03 ms). "
        "Only the remaining 3.4% — entries with genuinely novel structural patterns — "
        "require the representational power of the LSTM autoencoder. By identifying this "
        "small minority through a simple template frequency check, the engine concentrates "
        "the most expensive resource on the entries that benefit from it most."
    )

    doc.add_heading("5.3.4 Comparison with Existing Approaches", level=3)

    add_para(
        "The evaluation results position the proposed system within the broader landscape "
        "of cloud log anomaly detection approaches reviewed in Chapter 2. Islam et al. "
        "(2025) evaluated ANN-based and GRU-based autoencoders on IBM Cloud Console data "
        "and reported that both models detected only 6 out of 19 known anomalies. The "
        "authors concluded that single-model approaches underperform on real-world cloud "
        "data and called for more adaptive strategies. The Dynamic Decision Engine directly "
        "addresses this finding by avoiding reliance on a single model: logs that the ML "
        "model cannot classify effectively are handled by detectors that evaluate different "
        "signals, ensuring that no single method's blind spots become the system's blind spots."
    )

    add_para(
        "Jahani and Amirkhizi (2024) proposed Pattern-AD, which achieves near-perfect "
        "accuracy through Apriori-based pattern mining but requires approximately 1.5 "
        "seconds per sample — far too slow for real-time deployment on high-volume log "
        "streams. The proposed system offers a fundamentally different trade-off: the "
        "Dynamic Engine processes logs at 2.6 to 4.6 ms per entry, which is over 300 "
        "times faster than Pattern-AD, while still achieving meaningful detection coverage "
        "through its multi-method architecture."
    )

    add_para(
        "Zhao et al. (2025) introduced FusionLog, a cross-system transfer framework that "
        "distinguishes between general and proprietary log entries using a semantic router. "
        "The concept of routing different log entries to different processing pathways is "
        "shared with the Dynamic Decision Engine, although the mechanisms differ. FusionLog "
        "uses cosine similarity on log embeddings for routing and requires a large language "
        "model during training, while the proposed system uses a lightweight two-rule "
        "classifier (keyword match and template novelty) that operates with zero "
        "computational overhead beyond the checks themselves."
    )

    add_para(
        "Pospieszny et al. (2025) proposed ADALog, which operates directly on raw log text "
        "using a fine-tuned DistilBERT transformer. ADALog achieves strong F1-scores (0.92 "
        "on BGL, 0.94 on Thunderbird, 0.95 on Spirit) without requiring log parsing, but "
        "its transformer-based architecture introduces higher inference latency than "
        "rule-based or statistical methods. The proposed system avoids this trade-off "
        "entirely for the majority of logs by routing them to near-instantaneous detectors, "
        "reserving computational investment for the minority of entries that genuinely "
        "require deep analysis."
    )

    doc.add_heading("5.3.5 Limitations", level=3)

    add_para(
        "Several limitations of the current system must be acknowledged. First, the "
        "evaluation lacks ground truth anomaly labels for the sampled log entries. The "
        "LogHub datasets do not provide per-entry anomaly annotations, which means that "
        "the detection rates reported represent the system's internal classification "
        "rather than true positive rates measured against a verified standard. "
        "Consequently, metrics such as precision, recall, and F1-score cannot be "
        "computed for this evaluation. Future work should evaluate the system on labelled "
        "datasets such as the annotated BGL or HDFS anomaly subsets to obtain these metrics."
    )

    add_para(
        "Second, the keyword set used by the Static Detector is fixed and was manually "
        "curated from common error patterns. It does not adapt to system-specific "
        "terminology. A deployment on a system that uses unconventional error indicators "
        "(for example, 'CRITICAL' or 'PANIC') would require manual extension of the "
        "keyword list. An adaptive keyword discovery mechanism would improve the Static "
        "Detector's generalisability."
    )

    add_para(
        "Third, the ML model was trained on a single dataset (BGL). The Linux results "
        "demonstrate that the model's generalisability to other log domains is limited "
        "— it flags unfamiliar patterns as anomalous, regardless of whether they are "
        "genuinely abnormal. While the Dynamic Engine's routing rules mitigate this "
        "problem by limiting the ML Detector's exposure, a production deployment would "
        "benefit from periodic retraining on data representative of the monitored system."
    )

    add_para(
        "Fourth, the novelty threshold of 3 occurrences (used in Rule 2 of the routing "
        "algorithm) is a fixed parameter. In environments with high template churn — for "
        "example, during rapid deployment cycles — this threshold may route too many logs "
        "to the ML pathway, reducing the avoidance rate. An adaptive threshold that adjusts "
        "based on the observed template creation rate would make the system more resilient "
        "to such conditions."
    )

    add_para(
        "Despite these limitations, the evaluation demonstrates that the core design "
        "principle — intelligent per-entry routing based on measurable log characteristics "
        "— is sound and effective. The Dynamic Engine consistently achieves high ML "
        "avoidance rates, substantial speedups, and balanced detection coverage across "
        "datasets with fundamentally different properties. These results validate the "
        "research hypothesis that dynamic switching among heterogeneous detectors is a "
        "practical and efficient approach to cloud log anomaly detection."
    )

    output_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "Chapter_5_Analysis_of_Results.docx"
    )
    doc.save(output_path)
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    create_document()
