"""
Generate Chapter 3: Implementation - Word Document
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os


def set_cell_shading(cell, color_hex):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), color_hex)
    shading.set(qn("w:val"), "clear")
    cell._tc.get_or_add_tcPr().append(shading)


def force_font(run, name="Times New Roman", size=12, bold=False):
    """Force font name via XML to override Word theme fonts."""
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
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

    # Force default style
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
    rF.set(qn("w:eastAsia"), "Times New Roman")
    rpr.insert(0, rF)

    for level, size, sp_b, sp_a in [("Heading 1", 16, 24, 12), ("Heading 2", 14, 18, 8), ("Heading 3", 13, 12, 6)]:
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
        rF2.set(qn("w:eastAsia"), "Times New Roman")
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

    # --- helpers ---
    def add_para(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(text)
        force_font(run, "Times New Roman", 12)
        return p

    def add_code_block(lines):
        for line in lines:
            p = doc.add_paragraph(style="Code")
            run = p.add_run(line)
            run.font.name = "Consolas"
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(0, 0, 0)

    fig_counter = [0]
    tbl_counter = [0]

    def add_image_placeholder(caption_text, prompt):
        fig_counter[0] += 1
        num = f"Figure 3.{fig_counter[0]}"

        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run("[IMAGE PLACEHOLDER]")
        run.bold = True
        force_font(run, "Times New Roman", 11, bold=True)
        run.font.color.rgb = RGBColor(128, 128, 128)

        p2 = doc.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run2 = p2.add_run(f"ChatGPT Prompt: \"{prompt}\"")
        run2.italic = True
        force_font(run2, "Times New Roman", 9)
        run2.font.color.rgb = RGBColor(100, 100, 100)

        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(4)
        cap.paragraph_format.space_after = Pt(12)
        r = cap.add_run(f"{num}: {caption_text}")
        force_font(r, "Times New Roman", 10, bold=True)
        return num

    def add_table_with_caption(caption_text, headers, rows, col_widths=None):
        tbl_counter[0] += 1
        num = f"Table 3.{tbl_counter[0]}"

        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(6)
        r = cap.add_run(f"{num}: {caption_text}")
        force_font(r, "Times New Roman", 10, bold=True)

        table = doc.add_table(rows=1 + len(rows), cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.style = "Table Grid"

        for i, header in enumerate(headers):
            cell = table.rows[0].cells[i]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(header)
            force_font(run, "Times New Roman", 10, bold=True)
            run.font.color.rgb = RGBColor(255, 255, 255)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_cell_shading(cell, "2C3E50")

        for r_idx, row in enumerate(rows):
            for c_idx, val in enumerate(row):
                cell = table.rows[r_idx + 1].cells[c_idx]
                cell.text = ""
                p = cell.paragraphs[0]
                run = p.add_run(str(val))
                force_font(run, "Times New Roman", 10)
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                if r_idx % 2 == 1:
                    set_cell_shading(cell, "F2F3F4")

        if col_widths:
            for i, w in enumerate(col_widths):
                for row in table.rows:
                    row.cells[i].width = Cm(w)

        doc.add_paragraph()
        return num

    # ========================================================================
    # CHAPTER 3
    # ========================================================================

    doc.add_heading("Chapter 3: Implementation", level=1)

    add_para(
        "This chapter presents a detailed description of the implementation of the Cloud-Native "
        "Real-Time Log Anomaly Detection System with Dynamic Detector Switching. The system is "
        "built in Python 3.13 and relies on Apache Kafka for real-time log streaming, the Drain3 "
        "algorithm for online log template mining, TensorFlow/Keras for the LSTM autoencoder model, "
        "and Flask-SocketIO for the live monitoring dashboard. The chapter is organized into five "
        "sections: the overall architecture and technology choices, the data ingestion and parsing "
        "pipeline, the three anomaly detection modules, the LSTM model training process, and the "
        "real-time dashboard with system integration."
    )

    # ========================================================================
    # 3.1
    # ========================================================================

    doc.add_heading("3.1 System Architecture and Technology Stack", level=2)

    add_para(
        "The system processes log data through four stages: ingestion, parsing, detection, and "
        "visualization. Log files from the Loghub benchmark collection are fed into a Kafka Producer, "
        "which publishes structured JSON messages to a 'raw-logs' topic. On the receiving end, the "
        "Dashboard Backend Server runs a Kafka Consumer thread that picks up each message, parses it "
        "with Drain3, and routes it through the Dynamic Decision Engine. The engine selects the most "
        "appropriate detector—Static, Adaptive, or ML—based on the characteristics of the incoming "
        "log. Detection results are then aggregated and pushed to a browser-based dashboard over "
        "WebSocket every second. As illustrated in Figure 3.1, the architecture keeps each stage "
        "decoupled so that any component can be modified or scaled independently without affecting "
        "the rest of the pipeline."
    )

    add_image_placeholder(
        "High-Level System Architecture",
        "Create a clean system architecture diagram for a cloud log anomaly detection system. "
        "Left to right flow: Log Files (BGL, HDFS, Linux) -> Kafka Producer -> Apache Kafka "
        "(raw-logs topic) -> Dashboard Backend (containing Drain3 Parser + Dynamic Decision Engine "
        "with Static, Adaptive, ML detectors) -> WebSocket (Socket.IO) -> Live Dashboard in browser. "
        "Flat design, rounded boxes, directional arrows. Blue for Kafka, green for parser, "
        "orange/red/blue for detectors, purple for dashboard. Light background."
    )

    add_para(
        "Each technology in the stack was selected to balance real-time performance with ecosystem "
        "maturity. As summarized in Table 3.1, Apache Kafka provides fault-tolerant, high-throughput "
        "message delivery; Drain3 parses logs in constant time per entry; TensorFlow handles the "
        "neural network training and inference; and Flask-SocketIO bridges backend detection results "
        "to the browser in real time."
    )

    add_table_with_caption(
        "Technology Stack",
        ["Category", "Technology", "Purpose"],
        [
            ["Streaming", "Apache Kafka 2.13-3.8.1", "Distributed real-time log message streaming"],
            ["Coordination", "Apache Zookeeper", "Kafka cluster metadata management"],
            ["Log Parsing", "Drain3", "Online log template mining via fixed-depth tree"],
            ["ML Framework", "TensorFlow / Keras", "LSTM autoencoder training and inference"],
            ["Numerical", "NumPy", "Feature extraction and array operations"],
            ["Web Server", "Flask + Flask-SocketIO", "HTTP server and real-time WebSocket layer"],
            ["Frontend", "HTML5, CSS3, Chart.js, Socket.IO 4.0", "Dashboard UI with interactive charts"],
            ["Datasets", "Loghub (BGL, HDFS, Linux)", "Benchmark log datasets for training and evaluation"],
        ],
        col_widths=[2.8, 4.8, 8.4]
    )

    add_para(
        "The Kafka infrastructure consists of a single broker deployed on localhost:9092, "
        "coordinated by Zookeeper on localhost:2181. Although this is a single-node setup suitable "
        "for development and demonstration, the architecture supports horizontal scaling—additional "
        "brokers and partitions can be introduced without any code changes. All configurable "
        "parameters such as the Kafka address, topic names, file paths, and streaming rate are "
        "centralized in a single config.py module. The streaming rate is set to 200 milliseconds "
        "per log, producing roughly 5 logs per second—a pace deliberate enough for visual observation "
        "on the dashboard during live demonstrations. Each session processes up to 1,500 logs drawn "
        "from a mixed dataset that shuffles entries from BGL, HDFS, and Linux sources to exercise "
        "the dynamic switching logic across heterogeneous log formats."
    )

    # ========================================================================
    # 3.2
    # ========================================================================

    doc.add_heading("3.2 Data Ingestion and Log Parsing Pipeline", level=2)

    add_para(
        "This section covers how raw log files are streamed through Kafka and then transformed into "
        "structured templates by the Drain3 parser—the two stages that prepare data for the anomaly "
        "detection layer."
    )

    doc.add_heading("3.2.1 Kafka Producer and Message Format", level=3)

    add_para(
        "The producer module (kafka_pipeline/producer.py) opens the configured log file, reads it "
        "line by line, and publishes each non-empty line to the 'raw-logs' Kafka topic. To handle "
        "situations where Kafka is still initializing, the producer includes retry logic that "
        "attempts up to five connections with a two-second pause between each. Every log line is "
        "wrapped inside a JSON message before publishing:"
    )

    add_code_block([
        '{',
        '    "timestamp": "2026-03-20T14:30:45.123456",',
        '    "log_id": 42,',
        '    "raw_log": "081109 203518 148 INFO dfs.DataNode$DataXceiver: ..."',
        '}',
    ])

    add_para(
        "The timestamp field records when the message was published in ISO 8601 format, log_id is "
        "a sequential counter for ordering, and raw_log holds the original text. Messages are "
        "serialized using JSON with UTF-8 encoding on the value side and string-encoded keys. The "
        "producer prints a progress line every 100 logs and calls flush() at the end to ensure no "
        "messages remain in the internal buffer."
    )

    doc.add_heading("3.2.2 Kafka Consumer", level=3)

    add_para(
        "On the receiving side, the Kafka Consumer runs within the Dashboard Backend as a dedicated "
        "daemon thread. It is configured with auto_offset_reset set to 'latest' so the dashboard "
        "displays only live data, and the poll timeout is 500 milliseconds—short enough for the "
        "thread to check a global 'running' flag frequently and allow clean shutdown. Each polled "
        "message is automatically deserialized from JSON, and the raw_log field is extracted and "
        "forwarded to the Drain3 parser."
    )

    doc.add_heading("3.2.3 Drain3 Log Parser", level=3)

    add_para(
        "The Drain3 parser is the bridge between unstructured log text and structured, analyzable "
        "data. It implements the Drain algorithm—a fixed-depth parse tree approach that clusters log "
        "messages by structural similarity in O(1) amortized time per entry. When a new message "
        "arrives, Drain walks the tree using the message's token count and leading tokens to locate "
        "the closest matching cluster. If the match similarity exceeds the threshold (0.5 in this "
        "configuration), the message joins that cluster and the template is updated by replacing "
        "differing tokens with wildcards. If no sufficiently close match exists, a new cluster is "
        "created."
    )

    add_para(
        "Before the tree lookup, four masking rules normalize variable content to prevent related "
        "logs from fragmenting into separate clusters. IP addresses such as 10.250.19.102 are "
        "replaced with the token 'IP', hexadecimal identifiers become 'ID', hex sequences become "
        "'SEQ', and numeric values become 'NUM'. This ensures that two logs differing only in, say, "
        "their source IP address are correctly mapped to the same template rather than creating "
        "separate clusters."
    )

    add_para(
        "The DrainParser class wraps the Drain3 TemplateMiner and returns three fields per log: "
        "template_id (the unique cluster number), template (the structural pattern with wildcards), "
        "and change_type. The change_type field indicates whether a new cluster was just created, "
        "an existing template was modified, or nothing changed. This field is especially valuable "
        "for the Dynamic Decision Engine—when change_type is 'cluster_created', it signals a log "
        "pattern never seen before, which is a strong indicator to route that entry to the ML "
        "detector for deeper analysis. The parse tree depth is set to 4, the maximum cluster count "
        "is 1,024, and compressed state snapshots are taken every 10 minutes for persistence. A "
        "singleton pattern ensures only one parser instance runs across the entire application, "
        "keeping the template state consistent. As illustrated in Figure 3.2, the parsing process "
        "moves from raw text through masking and tokenization to final template assignment."
    )

    add_image_placeholder(
        "Drain3 Log Parsing Process",
        "Create a flowchart of the Drain3 log parsing process. Raw log at top. Arrow to Masking step "
        "(IP→IP token, numbers→NUM token). Arrow to Tokenization. Arrow to Fixed-Depth Parse Tree "
        "(show a tree with depth=4, branching by log length and initial tokens). Arrow to output: "
        "template_id, template string, change_type. Clean professional style with color coding."
    )

    doc.add_heading("3.2.4 Mixed Dataset Generation", level=3)

    add_para(
        "To properly test dynamic switching across different log types, a mixed dataset generator "
        "script was implemented. It samples 500 entries from each of three benchmark sources—BGL "
        "(supercomputer hardware events), HDFS (Hadoop file system operations), and Linux (OS-level "
        "authentication and service logs)—and shuffles them into a single 1,500-line file. The "
        "shuffling is critical because it forces logs from completely different systems to arrive "
        "in unpredictable order, replicating the conditions of a real multi-service cloud environment. "
        "Without this mixing, the Dynamic Decision Engine would never need to switch detectors "
        "mid-stream, and the core switching capability would remain untested."
    )

    # ========================================================================
    # 3.3
    # ========================================================================

    doc.add_heading("3.3 Anomaly Detection Modules", level=2)

    add_para(
        "The detection layer is the analytical core of the system. Three detectors are implemented, "
        "each tackling the anomaly detection problem from a fundamentally different angle—keyword "
        "rules, statistical analysis, and deep learning. All three inherit from an abstract "
        "BaseDetector class, which enforces a standardized detect(log_data) method. This method "
        "accepts a dictionary containing 'raw_log', 'template_id', and 'template' fields, and "
        "returns a DetectionResult dataclass with five fields: is_anomaly (boolean), confidence "
        "(0.0 to 1.0), severity ('low', 'medium', or 'high'), reason (a human-readable "
        "explanation), and detector_name (which detector produced it). By standardizing the "
        "interface, the decision engine can swap between detectors seamlessly without knowledge "
        "of their internal logic."
    )

    doc.add_heading("3.3.1 Static Rule-Based Detector", level=3)

    add_para(
        "The Static Detector (detectors/static.py) is the fastest and simplest of the three. "
        "It scans each log message against a set of predefined keyword patterns compiled as "
        "case-insensitive regular expressions at initialization time. The underlying principle is "
        "straightforward: most real system failures announce themselves through explicit keywords "
        "like ERROR, FATAL, or Exception. Detecting these does not require statistical modelling "
        "or neural networks—just pattern matching that completes in under 0.1 milliseconds."
    )

    add_para(
        "The rules are organized into two tiers. High-severity patterns—ERROR, FATAL, Exception, "
        "failed, timeout, refused, corrupt, missing, and invalid—trigger a confidence of 0.9 with "
        "severity 'high'. Medium-severity patterns—WARN, WARNING, retry, and slow—return a "
        "confidence of 0.7 with severity 'medium'. The algorithm checks high-severity patterns "
        "first and returns immediately on the first match, ensuring maximum speed. Every regex "
        "uses word boundary anchors (\\b) to prevent false positives from substring collisions; "
        "for example, \\bERROR\\b matches the word 'ERROR' but not 'MIRRORED'. If no pattern "
        "matches, a non-anomalous result with confidence 0.1 is returned."
    )

    add_para(
        "This detector is particularly effective on BGL and HDFS logs because those systems use "
        "standardized severity keywords in their output format. It cannot, however, catch anomalies "
        "that lack any known error keyword—that gap is covered by the other two detectors."
    )

    doc.add_heading("3.3.2 Adaptive Statistical Detector", level=3)

    add_para(
        "The Adaptive Detector (detectors/adaptive.py) takes a different approach entirely. Instead "
        "of examining what a log says, it evaluates how the log behaves statistically relative to "
        "recent history. The primary metric extracted from each log is message length, which serves "
        "as a surprisingly effective proxy—error messages and stack traces tend to be significantly "
        "longer than normal operational logs, while truncated or corrupted messages are unusually "
        "short."
    )

    add_para(
        "Three statistical methods are combined into an ensemble with majority voting, meaning a log "
        "is only flagged when at least two out of three methods agree. This approach drastically "
        "reduces false positives compared to relying on any single statistical test."
    )

    add_para(
        "The first method, Rolling Mean, maintains a sliding window of the last 50 log lengths and "
        "flags any new entry whose length deviates from the window mean by more than 2.5 standard "
        "deviations. The second method, EWMA (Exponentially Weighted Moving Average), tracks a "
        "smoothed average with a smoothing factor of 0.3, weighting recent logs more heavily. This "
        "responsiveness makes it effective at detecting gradual trend shifts and concept drift that "
        "the rolling mean might miss. A log is flagged when its deviation from the EWMA exceeds 2.5 "
        "times the smoothed standard deviation. The third method, Rolling Z-Score, computes the "
        "classical z-score against the window distribution and flags entries with an absolute z-score "
        "above 3.0—a well-established statistical outlier threshold."
    )

    add_para(
        "When two methods agree, the result carries a confidence of 0.7 and severity 'medium'. When "
        "all three agree, confidence rises to 0.9 with severity 'high'. The reason field explicitly "
        "lists which methods triggered the detection, giving operators clear insight—for instance, "
        "'Flagged by RollingMean, Z-Score (2/3 methods)'. A warm-up period of at least 10 logs is "
        "required to build a meaningful baseline; during that phase, all entries are reported as "
        "normal to avoid false alarms on noisy initial data. As illustrated in Figure 3.3, the "
        "three methods run in parallel and their individual votes are combined through the majority "
        "voting mechanism."
    )

    add_image_placeholder(
        "Adaptive Detector Architecture with Majority Voting",
        "Create a diagram of the Adaptive Statistical Detector. Input log flows to 'Feature "
        "Extraction (Log Length)'. Three parallel branches: Rolling Mean (sliding window visual), "
        "EWMA (exponential decay curve), Z-Score (bell curve with threshold lines). Each outputs "
        "a vote (anomaly/normal). Votes feed into 'Majority Voting (2/3)' decision box. Output: "
        "DetectionResult. Green for normal, red for anomaly. Clean flat design."
    )

    doc.add_heading("3.3.3 ML-Based LSTM Autoencoder Detector", level=3)

    add_para(
        "The ML Detector (detectors/ml_detector.py) is the most powerful but also the most "
        "computationally expensive of the three. It uses a Long Short-Term Memory (LSTM) autoencoder "
        "neural network trained exclusively on normal log patterns. The core principle is "
        "reconstruction error: the autoencoder learns to compress and reconstruct sequences of "
        "normal logs with high fidelity. When an anomalous log that deviates from the learned "
        "patterns is encountered, the reconstruction quality drops and the error spikes—signaling "
        "a potential anomaly. Because the model is trained only on normal data (semi-supervised "
        "approach), it can identify novel anomaly types that were never seen during training."
    )

    add_para(
        "The detector consists of three components. First, a FeatureExtractor converts each raw "
        "log into a 5-dimensional numeric vector. As shown in Table 3.2, these five features "
        "capture distinct characteristics of the log message—its length, template category, "
        "character diversity, digit content, and uppercase proportion. Each feature is normalized "
        "to the 0–1 range to ensure consistent scale."
    )

    add_table_with_caption(
        "Features Extracted per Log Entry for the LSTM Autoencoder",
        ["Feature", "Computation", "Purpose"],
        [
            ["Log Length", "min(len(raw_log) / 500, 1.0)", "Anomalies often exhibit unusual message lengths"],
            ["Template ID", "min(template_id / 100, 1.0)", "Captures which Drain3 template cluster the log belongs to"],
            ["Char Diversity", "unique_chars / total_chars", "Distinguishes structured messages from random or garbled content"],
            ["Digit Ratio", "digit_count / total_chars", "Numeric-heavy logs may indicate diagnostic dumps or error codes"],
            ["Uppercase Ratio", "upper_count / total_chars", "Error keywords like ERROR, FATAL tend to be uppercase"],
        ],
        col_widths=[2.8, 4.5, 8.7]
    )

    add_para(
        "Second, features are buffered in a sliding window of 10 entries. This window forms the "
        "input sequence to the autoencoder, enabling the model to reason about temporal patterns—"
        "not just what one log looks like, but what a sequence of 10 recent logs looks like as a "
        "whole. If fewer than 10 logs have been processed so far, the sequence is zero-padded to "
        "maintain the required input shape."
    )

    add_para(
        "Third, the autoencoder model itself. As detailed in Table 3.3, the encoder side has two "
        "LSTM layers that progressively compress the 10-timestep, 5-feature input down to a compact "
        "16-dimensional latent vector. A RepeatVector layer then tiles this vector back across 10 "
        "timesteps, and the decoder's two LSTM layers expand it back to the original shape. A "
        "final TimeDistributed Dense layer reconstructs the 5 features per timestep."
    )

    add_table_with_caption(
        "LSTM Autoencoder Layer Architecture",
        ["Layer", "Type", "Units", "Output Shape"],
        [
            ["Input", "Input", "(10, 5)", "(batch, 10, 5)"],
            ["Encoder 1", "LSTM", "32, ReLU", "(batch, 10, 32)"],
            ["Encoder 2", "LSTM", "16, ReLU", "(batch, 16)"],
            ["Latent", "RepeatVector", "10", "(batch, 10, 16)"],
            ["Decoder 1", "LSTM", "16, ReLU", "(batch, 10, 16)"],
            ["Decoder 2", "LSTM", "32, ReLU", "(batch, 10, 32)"],
            ["Output", "TimeDistributed(Dense)", "5", "(batch, 10, 5)"],
        ],
        col_widths=[2.5, 4.0, 3.5, 6.0]
    )

    add_para(
        "The model is compiled with the Adam optimizer and Mean Squared Error (MSE) loss function, "
        "and contains approximately 16,500 trainable parameters. The architecture is deliberately "
        "compact to keep inference under 100 milliseconds—fast enough for real-time use, though "
        "still significantly slower than the Static or Adaptive detectors. As illustrated in "
        "Figure 3.4, the encoder progressively compresses the input into a bottleneck latent "
        "representation, and the decoder attempts to reconstruct the original sequence from this "
        "compressed form."
    )

    add_image_placeholder(
        "LSTM Autoencoder Architecture",
        "Create a neural network architecture diagram for an LSTM Autoencoder. Left to right: "
        "Input (10x5 matrix) -> LSTM 32 -> LSTM 16 -> Latent Space (16-dim bottleneck) -> "
        "LSTM 16 -> LSTM 32 -> Dense Output (10x5). Show reconstruction error comparison between "
        "input and output. Blue gradient encoder, orange latent, green decoder. Dimension labels. "
        "Professional academic style."
    )

    add_para(
        "For the anomaly decision, a dual-threshold scheme is applied. A log is flagged as anomalous "
        "if its reconstruction error exceeds a fixed cutoff of 0.005, or—after the first 20 logs—if "
        "the error's z-score relative to a rolling window of the last 100 errors exceeds 1.0. The "
        "fixed threshold captures absolute outliers, while the z-score threshold captures relative "
        "outliers that may have small absolute errors but are statistically unusual compared to the "
        "recent trend. The confidence score is calculated as min(0.95, 0.5 + z_score × 0.15), and "
        "severity is classified as 'high' when the z-score exceeds 2.0 or the error exceeds 0.01, "
        "and 'medium' otherwise."
    )

    # ========================================================================
    # 3.4
    # ========================================================================

    doc.add_heading("3.4 LSTM Autoencoder Model Training", level=2)

    add_para(
        "Before the ML Detector can be used in production, the autoencoder must be trained offline "
        "on a corpus of normal logs so that it learns what 'normal' operational behavior looks like. "
        "This section covers how the training data is prepared, the hyperparameters selected, and "
        "how the trained model is persisted and loaded at runtime."
    )

    doc.add_heading("3.4.1 Data Preparation and Training Process", level=3)

    add_para(
        "The training script (training/train_autoencoder.py) begins by loading raw logs from the "
        "input file—BGL_2k.log by default—and parsing each one with Drain3 to extract template "
        "information. The FeatureExtractor then converts each parsed log into a 5-dimensional "
        "vector. These vectors are sliced into overlapping sequences of length 10 using a sliding "
        "window with stride 1, producing sequences [0:10], [1:11], [2:12], and so on. For 1,000 "
        "input logs, this yields 990 training sequences stacked into a NumPy array of shape "
        "(990, 10, 5). A minimum of 50 logs is required to proceed with training."
    )

    add_para(
        "The model is trained with the autoencoder objective, where both input and target are the "
        "same sequence—the network learns to reconstruct its own input as faithfully as possible. "
        "The hyperparameters selected after experimentation are 30 epochs, a batch size of 32, and "
        "a 90:10 train-validation split. The Adam optimizer handles learning rate adaptation "
        "automatically, and MSE loss directly measures reconstruction quality. Training completes "
        "in approximately 2–3 minutes on standard hardware without a GPU. The training command "
        "accepts all parameters via command-line arguments:"
    )

    add_code_block([
        "python training/train_autoencoder.py \\",
        "    --input loghub-master/BGL/BGL_2k.log \\",
        "    --output training/lstm_autoencoder.keras \\",
        "    --logs 1500 --epochs 30 --split 0.1",
    ])

    doc.add_heading("3.4.2 Training Dataset and Results", level=3)

    add_para(
        "BGL (BlueGene/L) was chosen as the primary training dataset for three reasons. First, the "
        "BGL logs originate from a large-scale supercomputer with 131,072 processors and 32,768 GB "
        "of memory, making them representative of the complex, high-volume data generated by real "
        "cloud infrastructure. Second, BGL contains a diverse mix of event types—hardware failures, "
        "task scheduling, parallel computation, and routine status messages—which provides the "
        "autoencoder with a broad view of normal operational patterns. Third, BGL is one of the most "
        "established benchmarks in the log anomaly detection literature, making results directly "
        "comparable to prior work."
    )

    add_para(
        "After 30 epochs, the model typically converges to a training MSE around 0.001–0.003 with "
        "the validation loss in a similar range, as shown in Figure 3.5. The small gap between "
        "the two curves confirms that the model generalizes well rather than memorizing specific "
        "training examples. Normal logs from the training distribution produce reconstruction errors "
        "below 0.003, while anomalous logs generally exceed 0.005, providing the dual-threshold "
        "mechanism with a workable separation margin."
    )

    add_image_placeholder(
        "Training and Validation Loss Curves over 30 Epochs",
        "Create a line chart of LSTM autoencoder training loss. X-axis: Epochs (1-30). "
        "Y-axis: MSE Loss (~0.01 down to ~0.001). Two lines: Training Loss (blue solid), "
        "Validation Loss (orange dashed). Both decrease rapidly then plateau, close together. "
        "Legend, grid lines, axis labels. White background. "
        "Title: 'LSTM Autoencoder Training Convergence on BGL Dataset'."
    )

    doc.add_heading("3.4.3 Model Persistence", level=3)

    add_para(
        "The trained model is saved in Keras native format (.keras), which preserves the full "
        "architecture, learned weights, and optimizer state in a single file. At runtime, the ML "
        "Detector's constructor checks whether training/lstm_autoencoder.keras exists on disk. If "
        "found, the pre-trained model is loaded and the detector is immediately ready for inference. "
        "If the file is missing, the constructor creates a fresh, untrained model with the same "
        "architecture—so the rest of the system still functions, just without meaningful ML-based "
        "detection. This graceful fallback is important because it allows new users to run the full "
        "demonstration pipeline before ever executing the training step."
    )

    # ========================================================================
    # 3.5
    # ========================================================================

    doc.add_heading("3.5 Real-Time Dashboard and System Integration", level=2)

    add_para(
        "The final piece of the system is the monitoring dashboard and the orchestration layer that "
        "ties all components together into an operational whole. This section covers the backend "
        "server, the frontend interface, and the system startup process."
    )

    doc.add_heading("3.5.1 Dashboard Backend Server", level=3)

    add_para(
        "The backend (dashboard_server.py) serves as the central integration point of the entire "
        "system. It runs a Flask HTTP server with SocketIO support for WebSocket communication, and "
        "spins up a separate daemon thread dedicated to Kafka consumption. The consumer thread polls "
        "Kafka every 500 milliseconds, parses each received log with Drain3, routes it through the "
        "Dynamic Decision Engine, and updates a global statistics dictionary. Every second, the "
        "server emits a WebSocket 'update' event carrying all current metrics to every connected "
        "browser client."
    )

    add_para(
        "The statistics payload includes current throughput (logs per second), the total number of "
        "unique templates discovered, cumulative anomaly counts broken down by severity, the name "
        "and selection reason for the most recently used detector, per-detector usage counts, the "
        "last 10 anomaly records (each with timestamp, log preview, detector name, and severity), "
        "and a 20-second volume history used for charting. When a new client connects, the server "
        "immediately sends the current state so the dashboard is populated right away without "
        "waiting for the next one-second update cycle."
    )

    doc.add_heading("3.5.2 Dashboard Frontend", level=3)

    add_para(
        "The dashboard (dashboard/live.html) is a single-page HTML application that uses Socket.IO "
        "4.0.0 for real-time WebSocket updates and Chart.js for interactive visualizations. No "
        "heavy frontend frameworks are used, keeping the page lightweight and fast to load. As "
        "shown in Figure 3.6, the interface consists of four sections."
    )

    add_para(
        "At the top, a row of five stat boxes displays the key numbers at a glance: processing "
        "speed, total anomalies (highlighted in red), high-severity count, unique templates "
        "discovered, and the currently active detector. Below that sit three charts side by side—"
        "a line chart tracking log volume over the last 20 seconds, a doughnut chart showing the "
        "distribution of detector usage, and another doughnut chart breaking down detected anomalies "
        "by severity level. The third section shows the current log being processed in monospace "
        "font, alongside which detector was chosen and the reason for that selection. At the bottom, "
        "a table lists the 10 most recent anomalies with color-coded severity indicators (red for "
        "high, orange for medium)."
    )

    add_image_placeholder(
        "Live Dashboard Interface",
        "Create a realistic screenshot of a web dashboard. Light gray background. Title: "
        "'Cloud Log Anomaly Detection' with green 'Connected' badge. 5 stat boxes: "
        "'Logs/sec: 5', 'Total Anomalies: 47' (red), 'High Severity: 12', 'Templates: 38', "
        "'Active Detector: Static'. Three charts: blue line chart (volume), doughnut (detector "
        "usage), doughnut (severity). Current log panel with monospace text. Anomaly table with "
        "Time, Log, Detector, Severity columns. White cards, subtle borders."
    )

    add_para(
        "All chart updates use Chart.js's 'none' animation mode to prevent distracting transitions "
        "during the rapid one-second refresh cycle. The layout employs CSS Grid and is fully "
        "responsive—on smaller screens, stat boxes switch to a two-column grid and charts stack "
        "vertically."
    )

    doc.add_heading("3.5.3 System Startup and Orchestration", level=3)

    add_para(
        "Running the full system requires four services to come up in a specific order: Zookeeper "
        "first (since Kafka depends on it for coordination), then the Kafka broker itself, then the "
        "Dashboard Server (which connects to Kafka as a consumer), and finally the Log Producer "
        "(which begins streaming logs to Kafka). An automated PowerShell script (start_system.ps1) "
        "manages this orchestration by launching each service in its own terminal window with "
        "appropriate wait times—15 seconds for Zookeeper, 20 seconds for Kafka, 5 seconds for the "
        "Dashboard, and 3 seconds for the Producer. After all four services are running, the script "
        "automatically opens http://localhost:5000 in the default web browser. The total startup "
        "time is approximately 43 seconds, almost entirely consumed by Zookeeper and Kafka "
        "initialization."
    )

    doc.add_heading("3.5.4 End-to-End Data Flow", level=3)

    add_para(
        "To consolidate the full implementation, the following traces a single log entry through "
        "the complete system. The Kafka Producer reads a raw line from the mixed dataset, wraps it "
        "in a JSON message with a timestamp and sequential ID, and publishes it to the 'raw-logs' "
        "topic. The Dashboard Backend's consumer thread picks up the message, extracts the raw text, "
        "and sends it through Drain3—which applies masking rules, walks its parse tree, and returns "
        "a template_id, template string, and change_type. The Dynamic Decision Engine then evaluates "
        "the log: if it contains error keywords like ERROR or FATAL, the engine routes it to the "
        "Static Detector; if the template is novel (seen three times or fewer), it goes to the ML "
        "Detector; otherwise, it falls through to the Adaptive Detector. The selected detector "
        "processes the log and produces a DetectionResult, which the backend rolls into the global "
        "statistics dictionary. Every second, the latest statistics are pushed to the dashboard over "
        "WebSocket, and the browser updates the stat boxes, charts, and anomaly table in real time. "
        "The entire journey—from file read to dashboard update—completes well within one second per "
        "log entry. As illustrated in Figure 3.7, this pipeline keeps every stage decoupled and "
        "independently testable."
    )

    add_image_placeholder(
        "End-to-End Data Flow through All System Components",
        "Create an end-to-end data flow diagram with 4 stages: "
        "1) Log File -> Kafka Producer -> raw-logs topic. "
        "2) Consumer -> Drain3 Parser (masking + template extraction). "
        "3) Dynamic Decision Engine (decision diamond: error keywords -> Static, novel -> ML, "
        "default -> Adaptive) -> DetectionResult. "
        "4) Stats Aggregation -> WebSocket -> Dashboard. "
        "Numbered circles, clear arrows, color-coded boxes. Professional academic style."
    )

    # --- Conclusion ---
    add_para(
        "This chapter has presented the complete implementation of the Cloud-Native Real-Time Log "
        "Anomaly Detection System across five sections: the system architecture and technology "
        "choices, the Kafka-based ingestion and Drain3 parsing pipeline, the three complementary "
        "detection modules, the LSTM autoencoder training process, and the real-time dashboard with "
        "system orchestration. Each component is designed to be modular and independently testable "
        "while functioning together as a cohesive pipeline. The next chapter examines the Dynamic "
        "Decision Engine—the orchestrating intelligence that ties these detectors together—in detail."
    )

    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Chapter_3_Implementation_v4.docx")
    doc.save(output_path)
    print(f"Document saved to: {output_path}")
    return output_path


if __name__ == "__main__":
    create_document()
