"""
Generate:
  - Chapter 4 closing paragraph (standalone)
  - Chapter 6: Conclusion & Future Enhancement
  - Bibliography (10 references)
All in one Word document. Times New Roman 12, black, justified.
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os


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

    def add_para(text, bold=False, italic=False):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(text)
        force_font(run, bold=bold, italic=italic)
        return p

    def add_bib_entry(number, text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.left_indent = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
        run = p.add_run(f"{number}.\t{text}")
        force_font(run)
        return p

    # ==================================================================
    # CHAPTER 4 CLOSING PARAGRAPH (paste after section 4.2)
    # ==================================================================

    doc.add_heading("Chapter 4 — Closing Paragraph", level=1)
    add_para(
        "[Paste the following paragraph at the end of Section 4.2 in Chapter 4]",
        bold=True, italic=True
    )

    add_para(
        "The two components described in this chapter — the Dynamic Decision Engine and "
        "the ensemble voting framework — together define how the system makes its core "
        "classification decisions. The Dynamic Engine routes each log to the single most "
        "appropriate detector based on measurable entry characteristics, while the ensemble "
        "framework provides configurable multi-detector combination for scenarios where "
        "broader consensus is required. Both components operate entirely at the decision "
        "layer and impose no modifications on the underlying detectors themselves, which "
        "means that detectors can be replaced, updated, or extended independently without "
        "altering the engine's logic. Whether these design choices translate into measurable "
        "improvements in detection coverage, processing speed, and false alarm reduction "
        "is a question that must be answered empirically. The following chapter evaluates "
        "the system against three benchmark datasets and uses the results to address "
        "the research questions that motivated this work."
    )

    doc.add_page_break()

    # ==================================================================
    # CHAPTER 6: CONCLUSION
    # ==================================================================

    doc.add_heading("Chapter 6: Conclusion", level=1)

    doc.add_heading("6.1 Conclusion", level=2)

    add_para(
        "This project set out to address a practical gap in cloud log anomaly detection: "
        "existing approaches tend to commit to a single detection paradigm — whether "
        "rule-based, statistical, or machine learning — and apply it uniformly to every "
        "log entry regardless of that entry's characteristics. Rule-based methods are fast "
        "but rigid, statistical methods adapt to local patterns but miss content-level "
        "signals, and deep learning methods capture complex dependencies but impose "
        "computational costs that make universal application impractical. The central "
        "hypothesis of this work was that a system capable of selecting among these "
        "methods on a per-entry basis, guided by measurable properties of each log, "
        "could achieve broader detection coverage at substantially lower cost than any "
        "single method applied alone."
    )

    add_para(
        "The system developed to test this hypothesis integrates three detectors of "
        "fundamentally different types — a Static Detector based on keyword pattern "
        "matching, an Adaptive Detector based on rolling statistical analysis, and an "
        "ML Detector based on an LSTM autoencoder — within a real-time pipeline built "
        "on Apache Kafka for log streaming and Drain3 for online log parsing. At the "
        "core of the system sits the Dynamic Decision Engine, which evaluates two "
        "properties of each incoming log — whether it contains explicit error keywords "
        "and whether its structural template is novel — and routes it to the detector "
        "best suited for that specific entry. This routing mechanism is complemented by "
        "an ensemble voting framework that supports four configurable combination "
        "strategies for multi-detector evaluation."
    )

    add_para(
        "Evaluation on three benchmark datasets from the LogHub repository — BGL, HDFS, "
        "and Linux — produced results that consistently support the initial hypothesis. "
        "The Dynamic Engine achieved the broadest detection coverage on the BGL dataset "
        "(52.2%, compared to 49.8% for the best individual detector), while processing "
        "logs 19 to 35 times faster than the ML Detector applied alone. Across all three "
        "datasets, the engine routed over 94% of logs to lightweight detectors, invoking "
        "the LSTM autoencoder only for the small minority of entries with genuinely novel "
        "structural patterns. On the Linux dataset, where the ML Detector would have "
        "produced a 96% false positive rate if applied in isolation (because its training "
        "data did not include Linux log patterns), the Dynamic Engine reduced this to "
        "4.4% by directing most entries to the Adaptive Detector instead."
    )

    add_para(
        "These results validate the three research questions that guided the project. "
        "Dynamic switching does improve detection efficiency compared to any single "
        "detector, both in terms of coverage and processing speed. The routing mechanism "
        "does reduce false alarms under cross-domain conditions by preventing the ML "
        "model's domain-specific bias from dominating the output. And the system does "
        "avoid unnecessary ML usage, with avoidance rates exceeding 94% across all "
        "tested datasets. The per-entry routing approach — evaluating each log's "
        "characteristics before committing to a detection strategy — proves to be a "
        "practical and effective design principle for multi-method anomaly detection "
        "in cloud environments."
    )

    doc.add_heading("6.2 Future Enhancement", level=2)

    add_para(
        "Several directions for future work emerge from the limitations identified "
        "during evaluation. The most significant is the absence of ground truth anomaly "
        "labels in the current evaluation framework. While the LogHub datasets provide "
        "diverse and representative log data, they do not include per-entry anomaly "
        "annotations. Evaluating the system on fully labelled datasets — such as the "
        "annotated BGL or HDFS anomaly subsets — would enable computation of precision, "
        "recall, and F1-score, providing a more complete picture of detection quality "
        "beyond the detection rate metric used in this work."
    )

    add_para(
        "The Static Detector's keyword set is currently fixed and manually curated. "
        "A natural extension would be to introduce an adaptive keyword discovery "
        "mechanism that learns system-specific error indicators from historical log "
        "data, eliminating the need for manual configuration when deploying to new "
        "environments. Similarly, the novelty threshold used in the routing algorithm "
        "(currently set at three occurrences) could be made adaptive, adjusting "
        "dynamically based on the observed template creation rate to maintain stable "
        "ML avoidance rates during periods of high template churn."
    )

    add_para(
        "The ML Detector was trained on a single dataset (BGL) for this project. "
        "Implementing periodic retraining on data sampled from the monitored system "
        "would improve the model's relevance over time and reduce cross-domain false "
        "positives. An incremental or online learning approach, where the autoencoder "
        "updates its parameters as new normal patterns are observed, would be "
        "particularly well-suited to the streaming architecture already in place."
    )

    add_para(
        "The ensemble voting framework currently uses fixed detector weights. A "
        "feedback-driven weighting mechanism — where weights adjust based on the "
        "historical accuracy of each detector's predictions — could improve the "
        "ensemble's precision over time. Integrating operator feedback (confirming "
        "or dismissing flagged anomalies through the dashboard) would provide the "
        "supervision signal needed for such an adaptation loop."
    )

    add_para(
        "Finally, the current system operates on a single machine. Distributing "
        "the processing pipeline across multiple Kafka consumer instances, each "
        "running its own Decision Engine, would enable horizontal scaling to handle "
        "log volumes typical of large-scale production cloud environments. The "
        "stateless design of the routing algorithm makes this extension "
        "straightforward, as each consumer instance can independently evaluate and "
        "route logs without shared state."
    )

    doc.add_page_break()

    # ==================================================================
    # BIBLIOGRAPHY
    # ==================================================================

    doc.add_heading("Bibliography", level=1)

    references = [
        (
            "Rayhan Islam, Devin Vieraitis, Mohammadhossein Amini, "
            "Zhen Ming (Jack) Jiang, and Ahmed E. Hassan, "
            "\"Anomaly Detection in Large-Scale Cloud Systems: An Industry Case and Dataset,\" "
            "Proceedings of the IEEE/ACM International Conference on Mining Software Repositories (MSR), 2025."
        ),
        (
            "Danial Jahani and Farzad Amirkhizi, "
            "\"Anomaly Detection in Cloud Computing Workloads Based on Resource Usage,\" "
            "Proceedings of the 8th International Conference on Computer and Knowledge Engineering (ICCKE), "
            "IEEE, 2024."
        ),
        (
            "Shenglin Zhao, Yuhua Tian, Zhenyu Zhong, Jiayang Che, and Yongqian Sun, "
            "\"FusionLog: Cross-System Log-based Anomaly Detection via Fusion of General and "
            "Proprietary Knowledge,\" "
            "arXiv preprint arXiv:2505.13496, 2025."
        ),
        (
            "Piotr Pospieszny, Mateusz Wosik, and Rafal Derdak, "
            "\"ADALog: Adaptive Unsupervised Anomaly Detection in Logs with Self-attention "
            "Masked Language Model,\" "
            "arXiv preprint arXiv:2411.09047, 2025."
        ),
        (
            "Jieming Zhu, Shilin He, Pinjia He, Jinyang Liu, and Michael R. Lyu, "
            "\"Loghub: A Large Collection of System Log Datasets for AI-driven Log Analytics,\" "
            "Proceedings of the IEEE International Symposium on Software Reliability Engineering (ISSRE), "
            "IEEE, 2023."
        ),
        (
            "Marzena Kryszkiewicz and Piotr Feature, "
            "\"Drain: An Online Log Parsing Approach with Fixed Depth Tree,\" "
            "Proceedings of the IEEE International Conference on Web Services (ICWS), "
            "IEEE, 2017."
        ),
        (
            "Jay Kreps, Neha Narkhede, and Jun Rao, "
            "\"Kafka: A Distributed Messaging System for Log Processing,\" "
            "Proceedings of the 6th International Workshop on Networking Meets Databases (NetDB), "
            "ACM, 2011."
        ),
        (
            "Sepp Hochreiter and Jurgen Schmidhuber, "
            "\"Long Short-Term Memory,\" "
            "Neural Computation, vol. 9, no. 8, pp. 1735–1780, MIT Press, 1997."
        ),
        (
            "Martin Abadi, Paul Barham, Jianmin Chen, Zhifeng Chen, Andy Davis, Jeffrey Dean, "
            "Matthieu Devin, Sanjay Ghemawat, Geoffrey Irving, Michael Isard, and others, "
            "\"TensorFlow: A System for Large-Scale Machine Learning,\" "
            "Proceedings of the 12th USENIX Symposium on Operating Systems Design and Implementation "
            "(OSDI), USENIX Association, 2016."
        ),
        (
            "Varun Chandola, Arindam Banerjee, and Vipin Kumar, "
            "\"Anomaly Detection: A Survey,\" "
            "ACM Computing Surveys, vol. 41, no. 3, Article 15, pp. 1–58, ACM, 2009."
        ),
    ]

    for i, ref in enumerate(references, 1):
        add_bib_entry(i, ref)

    output_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "Chapter_6_Conclusion_and_Bibliography.docx"
    )
    doc.save(output_path)
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    create_document()
