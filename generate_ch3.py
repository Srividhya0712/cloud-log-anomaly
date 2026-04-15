"""
Chapter 3: Implementation - Word Document Generator
Generates a comprehensive 10-page Word document with 5 subsections.
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

doc = Document()
style = doc.styles['Normal']
font = style.font
font.name = 'Times New Roman'
font.size = Pt(12)
font.color.rgb = RGBColor(0, 0, 0)
style.paragraph_format.line_spacing = 1.5
for section in doc.sections:
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

def hsty(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = 'Times New Roman'
        run.font.color.rgb = RGBColor(0, 0, 0)
        run.font.size = Pt(14) if level == 1 else Pt(12)
    h.paragraph_format.line_spacing = 1.5
    for run in h.runs:
        rPr = run._element.get_or_add_rPr()
        rFonts = rPr.find(qn('w:rFonts'))
        if rFonts is None:
            rFonts = __import__('lxml.etree', fromlist=['etree']).SubElement(rPr, qn('w:rFonts'))
        rFonts.set(qn('w:ascii'), 'Times New Roman')
        rFonts.set(qn('w:hAnsi'), 'Times New Roman')
        rFonts.set(qn('w:cs'), 'Times New Roman')
    return h

def ap(text, bold=False, italic=False, indent=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0, 0, 0)
    run.bold = bold
    run.italic = italic
    p.paragraph_format.line_spacing = 1.5
    if indent: p.paragraph_format.first_line_indent = Inches(0.5)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p

def amp(parts, indent=False):
    p = doc.add_paragraph()
    for text, bold, italic in parts:
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0, 0, 0)
        run.bold = bold
        run.italic = italic
    p.paragraph_format.line_spacing = 1.5
    if indent: p.paragraph_format.first_line_indent = Inches(0.5)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p

def atbl(headers, rows):
    table = doc.add_table(rows=1+len(rows), cols=len(headers))
    table.style = 'Table Grid'
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        run = cell.paragraphs[0].add_run(h)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(0, 0, 0)
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx+1].cells[c_idx]
            cell.text = ''
            run = cell.paragraphs[0].add_run(str(val))
            run.font.name = 'Times New Roman'
            run.font.size = Pt(11)
            run.font.color.rgb = RGBColor(0, 0, 0)
    return table

def acb(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = 'Courier New'
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0, 0, 0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F5F5F5"/>')
    p._element.get_or_add_pPr().append(shading)
    return p

def img(prompt):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('[IMAGE PLACEHOLDER]')
    run.bold = True
    run.font.name = 'Times New Roman'
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(150, 0, 0)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run2 = p2.add_run(f'Image Generation Prompt: "{prompt}"')
    run2.italic = True
    run2.font.name = 'Times New Roman'
    run2.font.size = Pt(10)
    run2.font.color.rgb = RGBColor(100, 100, 100)
    p2.paragraph_format.space_after = Pt(12)

# ===== CHAPTER TITLE =====
hsty('Chapter 3: Implementation', level=1)
ap('This chapter presents a comprehensive and detailed description of the implementation of the Cloud Log Anomaly Detection System. The system is designed as a modular, real-time pipeline that ingests heterogeneous cloud log data, parses it into structured templates, and applies a dynamic multi-detector anomaly detection framework. The implementation integrates three complementary detection approaches\u2014static rule-based detection, adaptive statistical detection, and deep learning-based detection using an LSTM Autoencoder\u2014under a unified Dynamic Decision Engine that intelligently selects the most appropriate detector for each incoming log entry. The chapter is organized into five subsections covering the system architecture and technology stack, the data ingestion and preprocessing pipeline, the anomaly detection modules, the real-time streaming infrastructure, and the monitoring dashboard.', indent=True)
img("A high-level system architecture diagram of a cloud log anomaly detection system showing the complete data flow: log files feed into a Kafka Producer, which publishes to a Kafka topic (raw-logs). A Kafka Consumer reads from the topic, passes logs through a Drain3 Parser, then to a Dynamic Decision Engine that routes to three detectors (Static, Adaptive, ML-LSTM). Results flow to a Flask-SocketIO backend server which streams data via WebSocket to a real-time HTML/JS dashboard. Use clean boxes, arrows, and a modern technical diagram style with a light background.")

# ===== 3.1 =====
hsty('3.1 System Architecture and Technology Stack', level=2)
ap('The Cloud Log Anomaly Detection System is built upon a modular, event-driven architecture that separates concerns into distinct layers: data ingestion, log parsing, anomaly detection, decision orchestration, and real-time visualization. This layered design ensures that each component can be developed, tested, and maintained independently while facilitating seamless integration through well-defined interfaces. The architecture follows the producer\u2013consumer pattern, leveraging Apache Kafka as the central message broker to decouple log production from log consumption and analysis.', indent=True)

hsty('3.1.1 Overall System Design', level=3)
ap('The system is composed of six principal modules, each encapsulated in its own directory within the project structure. The project root directory, cloud-log-anomaly, contains the configuration file (config.py), startup scripts (start_system.ps1, stop_system.ps1), evaluation scripts (evaluation.py, benchmark.py), and the training script for the machine learning model (training/train_autoencoder.py). The six principal modules are: (1) the Kafka Pipeline module (kafka_pipeline/) responsible for streaming log data through the message broker; (2) the Parsing module (parsing/) which extracts structured templates from raw log messages using the Drain3 algorithm; (3) the Detectors module (detectors/) containing the three anomaly detection approaches; (4) the Decision Engine module (decision_engine/) which orchestrates detector selection; (5) the Dashboard module (dashboard/) providing the real-time web-based user interface; and (6) the Training module (training/) for training the LSTM Autoencoder model on normal log data.', indent=True)
atbl(['Module', 'Directory', 'Key Files', 'Responsibility'],
    [['Kafka Pipeline', 'kafka_pipeline/', 'producer.py, consumer.py', 'Log streaming via Kafka topics'],
     ['Log Parser', 'parsing/', 'drain_parser.py', 'Drain3-based template extraction'],
     ['Detectors', 'detectors/', 'base.py, static.py, adaptive.py, ml_detector.py', 'Three anomaly detection approaches'],
     ['Decision Engine', 'decision_engine/', 'engine.py, dynamic_engine.py', 'Detector selection and orchestration'],
     ['Dashboard', 'dashboard/', 'live.html', 'Real-time web visualization'],
     ['Backend Server', 'root', 'dashboard_server.py', 'Flask-SocketIO WebSocket server'],
     ['Training', 'training/', 'train_autoencoder.py', 'LSTM Autoencoder model training'],
     ['Configuration', 'root', 'config.py, drain3.ini', 'System-wide settings and parameters']])
ap('')

hsty('3.1.2 Technology Stack', level=3)
ap('The implementation leverages a carefully selected technology stack that balances performance, maintainability, and ecosystem support. The entire system is implemented in Python 3.8+, chosen for its rich ecosystem of data science, machine learning, and web development libraries. The following table summarizes the key technologies and their roles in the system.', indent=True)
atbl(['Technology', 'Version', 'Purpose'],
    [['Python', '3.8+', 'Primary programming language for all modules'],
     ['Apache Kafka', '2.13-3.8.1', 'Distributed message broker for real-time log streaming'],
     ['Apache Zookeeper', 'Bundled with Kafka', 'Distributed coordination for Kafka cluster management'],
     ['TensorFlow / Keras', 'Latest stable', 'Deep learning framework for LSTM Autoencoder'],
     ['Drain3', 'Latest', 'Online log parsing library implementing the Drain algorithm'],
     ['Flask', 'Latest', 'Lightweight web framework for the dashboard backend server'],
     ['Flask-SocketIO', 'Latest', 'WebSocket support for real-time bidirectional communication'],
     ['kafka-python', 'Latest', 'Python client library for Apache Kafka APIs'],
     ['NumPy', 'Latest', 'Numerical computing for feature extraction and arrays'],
     ['Chart.js', '4.0.0', 'JavaScript charting library for dashboard visualizations'],
     ['Socket.IO', '4.0.0', 'Client-side WebSocket library for real-time updates']])
ap('')

hsty('3.1.3 Configuration Management', level=3)
ap('The system employs a centralized configuration approach through the config.py module, which defines all configurable parameters in a single location. This design enables easy modification of system behavior without altering the core logic of any module. The configuration includes Kafka connection settings (broker address at localhost:9092, topic names for raw-logs and parsed-logs, and consumer group identifier), file paths for the three log datasets (HDFS, BGL, Linux) and the mixed heterogeneous dataset, Drain3 parser configuration file path, and streaming parameters including the producer delay (200 milliseconds between messages, yielding approximately 5 logs per second) and the default maximum log count of 1,500 for test runs.', indent=True)
ap('The Drain3 algorithm is configured through a separate drain3.ini file that specifies masking rules for normalizing variable components in log messages (IP addresses, hexadecimal sequences, and numeric values are replaced with placeholder tokens such as IP, SEQ, and NUM), parser parameters including similarity threshold (0.5), parse tree depth (4), maximum children per node (100), and maximum clusters (1,024). The snapshot interval is set to 10 minutes with state compression enabled, and profiling is enabled with a 60-second reporting interval.', indent=True)

hsty('3.1.4 Project Directory Structure', level=3)
ap('The following listing presents the complete directory structure of the project, illustrating the modular organization of the codebase:', indent=True)
acb('cloud-log-anomaly/\n\u251c\u2500\u2500 config.py                  # Centralized system configuration\n\u251c\u2500\u2500 drain3.ini                 # Drain3 parser configuration\n\u251c\u2500\u2500 requirements.txt           # Python dependency specifications\n\u251c\u2500\u2500 start_system.ps1           # Automated system startup script\n\u251c\u2500\u2500 dashboard_server.py        # Flask-SocketIO backend server\n\u251c\u2500\u2500 evaluation.py              # Research evaluation benchmark\n\u251c\u2500\u2500 benchmark.py               # Detector comparison benchmark\n\u251c\u2500\u2500 kafka_pipeline/\n\u2502   \u251c\u2500\u2500 producer.py            # Kafka log producer\n\u2502   \u2514\u2500\u2500 consumer.py            # Kafka log consumer with detection\n\u251c\u2500\u2500 parsing/\n\u2502   \u2514\u2500\u2500 drain_parser.py        # Drain3 log template parser\n\u251c\u2500\u2500 detectors/\n\u2502   \u251c\u2500\u2500 base.py                # Abstract base detector interface\n\u2502   \u251c\u2500\u2500 static.py              # Rule-based static detector\n\u2502   \u251c\u2500\u2500 adaptive.py            # Statistical adaptive detector\n\u2502   \u2514\u2500\u2500 ml_detector.py         # LSTM Autoencoder ML detector\n\u251c\u2500\u2500 decision_engine/\n\u2502   \u251c\u2500\u2500 engine.py              # Multi-strategy decision engine\n\u2502   \u2514\u2500\u2500 dynamic_engine.py      # Dynamic detector switching engine\n\u251c\u2500\u2500 training/\n\u2502   \u251c\u2500\u2500 train_autoencoder.py   # LSTM model training script\n\u2502   \u2514\u2500\u2500 lstm_autoencoder.keras  # Pre-trained model weights\n\u251c\u2500\u2500 dashboard/\n\u2502   \u2514\u2500\u2500 live.html              # Real-time live dashboard\n\u2514\u2500\u2500 loghub-master/             # Log datasets\n    \u251c\u2500\u2500 BGL/BGL_2k.log         # BlueGene/L supercomputer logs\n    \u251c\u2500\u2500 HDFS/HDFS_2k.log       # Hadoop Distributed File System logs\n    \u251c\u2500\u2500 Linux/Linux_2k.log     # Linux system logs\n    \u2514\u2500\u2500 mixed_logs.log         # Shuffled heterogeneous dataset')
img("A detailed component diagram showing the internal structure of the Cloud Log Anomaly Detection System. Show six colored boxes representing the modules: Kafka Pipeline (blue), Parsing (green), Detectors (orange with three sub-boxes for Static, Adaptive, ML), Decision Engine (red), Dashboard (purple), and Training (yellow). Draw arrows showing data flow between components. Include technology labels. Use a clean, professional UML-style diagram.")

# ===== 3.2 =====
hsty('3.2 Data Ingestion and Preprocessing Pipeline', level=2)
ap('The data ingestion and preprocessing pipeline forms the foundational layer of the system, responsible for reading raw log files, streaming them through the Kafka message broker, and transforming unstructured log messages into structured representations suitable for anomaly detection. This pipeline implements an Extract-Load-Transform (ELT) pattern where raw data is first loaded into the streaming infrastructure and then transformed during consumption.', indent=True)

hsty('3.2.1 Log Datasets and Data Sources', level=3)
ap('The system is designed to process logs from multiple heterogeneous sources, demonstrating its versatility across different cloud and high-performance computing environments. Three primary datasets from the Loghub benchmark repository are used:', indent=True)
amp([('BlueGene/L (BGL) Dataset: ', True, False), ('This dataset originates from the BlueGene/L supercomputer system at Lawrence Livermore National Labs, featuring 131,072 processors and 32,768 GB of memory. The BGL logs capture hardware status events, task scheduling operations, and the execution of parallel computing tasks. The dataset file (BGL_2k.log) contains 2,000 log entries including both normal operational messages and anomalous events such as hardware failures, kernel panics, and memory errors. The ML model in this system is primarily trained on BGL log data, making it the reference dataset for deep learning-based detection.', False, False)], indent=True)
amp([('Hadoop Distributed File System (HDFS) Dataset: ', True, False), ('The HDFS dataset records operations on the Hadoop distributed file system, including file access events, data replication activities, block allocation operations, and node status updates. The dataset file contains 2,000 log entries with identifiable block IDs, IP addresses, and operation types, making them particularly amenable to template-based parsing and rule-based detection.', False, False)], indent=True)
amp([('Linux System Dataset: ', True, False), ('The Linux dataset comprises system-level logs covering authentication events, service management operations, kernel messages, and system daemon activities. The dataset file contains 2,000 log entries with a significantly different format and vocabulary compared to BGL and HDFS logs. This format diversity makes Linux logs valuable for testing the system\u2019s ability to adapt to unfamiliar log structures.', False, False)], indent=True)
ap('To create a realistic heterogeneous log stream, the system includes a mixed dataset generator (create_mixed_dataset.py) that samples 500 logs from each source, shuffles them randomly, and writes the combined 1,500 logs to mixed_logs.log. The shuffling ensures frequent transitions in log format that exercise the dynamic detector switching capability.', indent=True)

hsty('3.2.2 Kafka Producer: Real-Time Log Streaming', level=3)
ap('The Kafka Producer module (kafka_pipeline/producer.py) reads log entries from dataset files and publishes them to the Kafka message broker as a continuous stream. The producer implements a robust connection mechanism with configurable retry logic: it attempts to connect up to five times with a two-second delay between retries. For each non-empty line, it constructs a JSON message containing a timestamp in ISO 8601 format, a sequential log_id, and the raw_log text. The message is published to the "raw-logs" Kafka topic with the log_id as the message key. A configurable delay (default 200 milliseconds) between messages yields approximately 5 logs per second. Progress is reported every 100 logs.', indent=True)
acb('# Core message structure created by the Kafka Producer\nmessage = {\n    "timestamp": "2026-03-20T14:30:00.000000",  # ISO 8601\n    "log_id": 42,                                # Sequential ID\n    "raw_log": "081109 203518 148 INFO dfs..."   # Original log\n}')

hsty('3.2.3 Log Parsing with Drain3', level=3)
ap('The log parsing module (parsing/drain_parser.py) implements the Drain algorithm for extracting structured templates from raw, unstructured log messages. Drain is an online, streaming log parser that organizes log messages into clusters based on structural similarity, replacing variable components (IP addresses, timestamps, numeric identifiers) with wildcard tokens while preserving the static template structure. This template extraction reduces dimensionality, enables identification of novel log patterns, and provides structured features (template IDs) for the detection algorithms.', indent=True)
ap('The DrainParser class wraps the Drain3 library\u2019s TemplateMiner, initializing it with configuration from drain3.ini. The parse method returns a dictionary containing template_id (unique cluster identifier), template (extracted pattern with wildcards), and change_type (none, cluster_created, or cluster_template_changed). Four masking rules are applied before template mining: hexadecimal MAC-like patterns \u2192 ID, IPv4 addresses \u2192 IP, hex sequences \u2192 SEQ, and numeric values \u2192 NUM. The parser tree uses similarity threshold 0.5, depth 4, maximum 100 children per node, and maximum 1,024 clusters.', indent=True)
img("A flowchart diagram showing the Drain3 log parsing process. Start with 'Raw Log Message' at top, show preprocessing with masking rules (IP \u2192 IP token, numbers \u2192 NUM). Then show the Drain parse tree traversal: root \u2192 depth nodes \u2192 similarity matching against clusters. Two outcomes: 'Matched existing template' and 'New cluster created'. Output shows structured data with template_id, template pattern, change_type.")

hsty('3.2.4 Kafka Consumer: Log Processing Pipeline', level=3)
ap('The Kafka Consumer module (kafka_pipeline/consumer.py) subscribes to the "raw-logs" topic and implements the complete processing pipeline: deserialization, parsing, detection, and reporting. It supports five detector modes via command-line arguments: static, adaptive, ml, decision (majority voting), and dynamic (intelligent switching). The consumer creates a KafkaConsumer with auto offset reset to "earliest", auto commit, and JSON deserialization. For each message, it extracts the raw log, parses it through DrainParser, constructs a log_data dictionary, and invokes the selected detector\u2019s detect method. Results are classified by severity and reported with visual indicators.', indent=True)

hsty('3.2.5 Mixed Dataset Generation', level=3)
ap('The create_mixed_dataset.py utility samples a configurable number of logs (default 500) from each source dataset, combines them, and performs random shuffling to interleave logs from different sources. This shuffling ensures the Dynamic Decision Engine encounters frequent transitions between different log formats, demonstrating its ability to dynamically select the appropriate detector. The resulting 1,500-log mixed dataset is configured as the default active log file in config.py.', indent=True)

# ===== 3.3 =====
hsty('3.3 Anomaly Detection Modules', level=2)
ap('The anomaly detection layer comprises three complementary detection approaches, each implemented as a separate class inheriting from a common abstract base class. This polymorphic design ensures all detectors expose a consistent interface, enabling the Decision Engine to work with any detector interchangeably.', indent=True)

hsty('3.3.1 Base Detector Interface', level=3)
ap('The BaseDetector class (detectors/base.py) defines the abstract contract that all detectors must fulfill. It declares a single abstract method, detect(log_data: dict), which accepts a dictionary containing the raw log text, template ID, and template pattern, and returns a DetectionResult dataclass with five fields: is_anomaly (boolean), confidence (0.0\u20131.0), severity ("low"/"medium"/"high"), reason (human-readable explanation), and detector_name. This standardized structure ensures all detectors produce directly comparable, displayable outputs.', indent=True)
acb('@dataclass\nclass DetectionResult:\n    is_anomaly: bool        # Whether log is anomalous\n    confidence: float       # Confidence score (0.0 to 1.0)\n    severity: str           # "low", "medium", or "high"\n    reason: str             # Human-readable explanation\n    detector_name: str      # Name of the detecting module')

hsty('3.3.2 Static Rule-Based Detector', level=3)
ap('The Static Detector (detectors/static.py) implements fast, interpretable anomaly detection based on predefined keyword patterns and regular expression matching. It maintains two ordered lists of compiled regex patterns: nine high-severity patterns (ERROR, FATAL, Exception, failed, timeout, refused, corrupt, missing, invalid) and four medium-severity patterns (WARN, WARNING, retry, slow). Each pattern uses word-boundary anchors (\\bKEYWORD\\b) with case-insensitive matching.', indent=True)
ap('The detection algorithm uses priority-based early exit: high-severity patterns are checked first, returning confidence 0.9 and severity "high" upon any match. If no high-severity match, medium-severity patterns return confidence 0.7 and severity "medium". Only if no patterns match does it return a negative result with confidence 0.1.', indent=True)
atbl(['Pattern Category', 'Keywords', 'Confidence', 'Severity'],
    [['High Severity', 'ERROR, FATAL, Exception, failed, timeout, refused, corrupt, missing, invalid', '0.9', 'High'],
     ['Medium Severity', 'WARN, WARNING, retry, slow', '0.7', 'Medium'],
     ['No Match', 'None detected', '0.1', 'Low']])
ap('')

hsty('3.3.3 Adaptive Statistical Detector', level=3)
ap('The Adaptive Detector (detectors/adaptive.py) combines three statistical methods under majority voting. It extracts the character length of each log message as a numeric metric, analyzed by three independent methods:', indent=True)
amp([('Rolling Mean Method: ', True, False), ('Maintains a sliding window of 50 recent values, computing mean and standard deviation. Values are flagged if deviation exceeds 2.5 times the standard deviation.', False, False)], indent=True)
amp([('EWMA Method: ', True, False), ('Maintains exponentially weighted moving averages (alpha=0.3) that adapt to trends. Values are flagged if deviation exceeds the threshold multiplier times the EWMA standard deviation.', False, False)], indent=True)
amp([('Z-Score Method: ', True, False), ('Computes classical z-scores relative to the rolling window. Values are flagged if absolute z-score exceeds 3.0 (99.7th percentile). Requires minimum 10 observations.', False, False)], indent=True)
ap('Anomalies require 2+ methods agreeing (majority voting). Confidence is 0.7 for two votes, 0.9 for three. Severity is "high" for unanimous agreement, "medium" otherwise. The first 10 logs always return non-anomalous ("Building statistical baseline").', indent=True)
img("A diagram illustrating the Adaptive Detector's majority voting mechanism. Show three parallel paths from 'Log Metric (length)': Rolling Mean with sliding window, EWMA with exponential decay, Z-Score with normal distribution curve. Three votes feed into a Majority Voting box. Show example: 2/3 agree = anomaly. Use color-coded paths (blue, green, orange).")

hsty('3.3.4 Machine Learning Detector: LSTM Autoencoder', level=3)
ap('The ML Detector (detectors/ml_detector.py) uses a Long Short-Term Memory (LSTM) Autoencoder neural network. The principle: the autoencoder learns to reconstruct normal log feature sequences; anomalous logs produce higher reconstruction errors.', indent=True)
amp([('Feature Extraction: ', True, False), ('The FeatureExtractor transforms each log into a 5D vector: (1) normalized log length (len/500, capped at 1.0), (2) normalized template ID (id/100, capped at 1.0), (3) character diversity (unique chars / total chars), (4) digit ratio (digits / total chars), (5) uppercase ratio (uppercase / total chars). A buffer of 10 recent feature vectors forms the input sequence.', False, False)], indent=True)
amp([('Model Architecture: ', True, False), ('Encoder: Input(10,5) \u2192 LSTM(32 units, ReLU) \u2192 LSTM(16 units, latent space). RepeatVector(10). Decoder: LSTM(16) \u2192 LSTM(32) \u2192 TimeDistributed Dense(5). Compiled with Adam optimizer and MSE loss.', False, False)], indent=True)
acb('Model Architecture:\nInput Shape:  (10, 5)    # 10 timesteps, 5 features\nLSTM Encoder: 32 units \u2192 16 units (latent space)\nRepeatVector: 16 \u2192 (10, 16)\nLSTM Decoder: 16 units \u2192 32 units\nDense Output: 32 \u2192 5    # Reconstruct original features\nLoss: MSE | Optimizer: Adam')
amp([('Anomaly Detection Logic: ', True, False), ('Reconstruction error (MSE) is computed between input and output sequences. Dual thresholding: fixed threshold at 0.005 and adaptive z-score threshold at 1.0 (relative to a rolling window of 100 errors). Confidence = min(0.95, 0.5 + z_score * 0.15). Severity "high" if z-score > 2.0 or error > 0.01.', False, False)], indent=True)
img("A diagram showing the LSTM Autoencoder architecture. Show encoder-decoder: Input (10x5) \u2192 LSTM(32) \u2192 LSTM(16, latent) \u2192 RepeatVector \u2192 LSTM(16) \u2192 LSTM(32) \u2192 Dense(5). Below show: compare input vs output, compute MSE, apply dual threshold. Use neural network diagram style with labeled dimensions.")

hsty('3.3.5 Model Training Pipeline', level=3)
ap('The LSTM Autoencoder is trained via training/train_autoencoder.py in three phases: (1) Data Loading: reads raw logs from a log file (default BGL_2k.log), parses each with DrainParser to extract template IDs. Requires minimum 50 logs. (2) Sequence Construction and Training: extracts 5D features, creates overlapping sequences of length 10. Trains with autoencoder objective (input = target), batch size 32, 30 epochs, 90:10 train-validation split. (3) Model Serialization: saves in .keras format (~255 KB). Multiple model variants (model_80_20.keras, model_90_10.keras) support comparative evaluation. The script accepts command-line arguments for input file, output path, max logs, epochs, and validation split.', indent=True)

# ===== 3.4 =====
hsty('3.4 Decision Engine and Dynamic Detector Switching', level=2)
ap('The Decision Engine layer represents the core intellectual contribution, orchestrating the three detectors into a cohesive, efficient detection system. Two implementations are provided: a multi-strategy ensemble engine and a dynamic switching engine.', indent=True)

hsty('3.4.1 Multi-Strategy Decision Engine', level=3)
ap('The DecisionEngine class (decision_engine/engine.py) implements an ensemble approach where all three detectors are invoked for every log, and results are combined using one of four configurable voting strategies:', indent=True)
amp([('Majority Voting: ', True, False), ('Anomaly if 2+ detectors agree. Final confidence = max confidence among agreeing detectors. Severity = highest reported. Balanced approach reducing false positives while maintaining coverage.', False, False)], indent=True)
amp([('Weighted Voting: ', True, False), ('Weights: Static=0.4, Adaptive=0.2, ML=0.4. Weighted score = sum(weight \u00d7 confidence) for flagging detectors. Anomaly if score \u2265 0.35. Prioritizes more reliable detectors.', False, False)], indent=True)
amp([('Any Voting: ', True, False), ('Anomaly if any detector flags. Most sensitive strategy, minimizing false negatives. Suitable for security-critical environments.', False, False)], indent=True)
amp([('All Voting: ', True, False), ('Anomaly only if all three agree unanimously. Most conservative strategy, minimizing false positives.', False, False)], indent=True)
atbl(['Strategy', 'Condition', 'FP Rate', 'FN Rate', 'Best Use Case'],
    [['Majority', '\u2265 2 agree', 'Low\u2013Medium', 'Low\u2013Medium', 'General-purpose balanced detection'],
     ['Weighted', 'Score \u2265 0.35', 'Configurable', 'Configurable', 'When detector reliability differs'],
     ['Any', 'Any 1 flags', 'Higher', 'Very Low', 'Security-critical environments'],
     ['All', 'All 3 agree', 'Very Low', 'Higher', 'High-precision needs']])
ap('')

hsty('3.4.2 Dynamic Decision Engine', level=3)
ap('The DynamicDecisionEngine class (decision_engine/dynamic_engine.py) implements the primary innovation: intelligent, per-log detector selection. Rather than running all three detectors, it evaluates each log\u2019s characteristics and routes it to the single most appropriate detector, significantly reducing computational overhead.', indent=True)
ap('The selection logic follows a three-rule priority cascade:', indent=True)
amp([('Rule 1 \u2013 Error Keywords \u2192 Static Detector: ', True, False), ('If the log contains ERROR, FATAL, WARN, WARNING, Exception, failed, timeout, crash, or corrupt, it routes to the Static Detector. Logs with explicit error indicators are most efficiently classified by pattern matching. Evaluated via a single compiled regex. Increments ml_calls_avoided counter.', False, False)], indent=True)
amp([('Rule 2 \u2013 Novel Template \u2192 ML Detector: ', True, False), ('If the template_id has been seen \u2264 3 times, the log routes to the ML Detector. Novel templates may represent unknown anomaly patterns requiring LSTM analysis. The engine tracks occurrence counts in a dictionary (template_counts).', False, False)], indent=True)
amp([('Rule 3 \u2013 Default \u2192 Adaptive Detector: ', True, False), ('All remaining logs route to the Adaptive Detector as the efficient baseline. Also increments ml_calls_avoided counter.', False, False)], indent=True)
img("A decision tree flowchart showing Dynamic Decision Engine logic. 'Incoming Log' \u2192 Diamond 'Contains error keywords?' \u2192 Yes: 'Static Detector' (blue). No \u2192 Diamond 'Novel template? (seen \u2264 3 times)' \u2192 Yes: 'ML Detector' (orange). No \u2192 'Adaptive Detector' (green). Each outputs DetectionResult. Show ML calls avoided counters on the Static and Adaptive paths.")

hsty('3.4.3 Statistics Tracking and Research Metrics', level=3)
ap('The Dynamic Engine maintains comprehensive statistics: total logs processed, per-detector usage counts, per-detector anomaly counts, cumulative execution time per detector, and ML calls avoided. Derived metrics include usage percentages, ML avoidance rate, and average time per log per detector. These directly support three research questions: Q1 (detection efficiency), Q2 (false alarm reduction under drift), Q3 (ML model usage avoidance). Each detection is timed using time.time(), and results are tagged with the detector name prefix in the reason field (e.g., "[Static] Error keyword detected").', indent=True)

hsty('3.4.4 Comparative Analysis of Engine Approaches', level=3)
ap('The ensemble engine provides higher confidence through multi-detector corroboration but runs all three detectors including the expensive ML detector. The dynamic engine sacrifices corroboration for significantly lower overhead by routing to a single detector. In typical operation, the dynamic engine routes ~30\u201340% to Static, ~50\u201360% to Adaptive, and only ~5\u201310% to ML, avoiding ML inference for approximately 85\u201395% of all logs. This selective invocation is the primary mechanism resolving the efficiency\u2013accuracy trade-off.', indent=True)

# ===== 3.5 =====
hsty('3.5 Real-Time Dashboard and Monitoring Interface', level=2)
ap('The monitoring dashboard provides a real-time, web-based interface for observing system operation, tracking anomaly detection performance, and understanding dynamic detector switching behavior. It consists of a Flask-SocketIO backend server and a responsive HTML/JavaScript frontend.', indent=True)

hsty('3.5.1 Backend Server Architecture', level=3)
ap('The dashboard backend (dashboard_server.py) is a Flask application with Flask-SocketIO for WebSocket support. It employs a multi-threaded design: the main thread serves HTTP and WebSocket connections, while a daemon thread runs the Kafka consumer loop. The consumer creates a KafkaConsumer configured with auto offset reset to "latest" (showing only real-time data), JSON deserialization, and 1,000ms timeout. For each message, it parses through DrainParser, runs DynamicDecisionEngine detection, and updates a global statistics dictionary tracking logs-per-second, templates, anomalies, severity breakdown, active detector, detector usage counts, recent anomalies (last 10), detector switching timeline, volume history (last 20 seconds), and anomaly confidence scores. Statistics are emitted via WebSocket at one-second intervals.', indent=True)

hsty('3.5.2 Frontend Dashboard Design', level=3)
ap('The frontend (dashboard/live.html) is a single-page application using HTML5, CSS3, JavaScript, Chart.js, and Socket.IO. It features a responsive grid layout organized into five sections:', indent=True)
amp([('Statistics Row: ', True, False), ('Five KPI boxes in a five-column grid showing Logs/sec, Total Anomalies (red), High Severity, Templates (unique Drain3 templates), and Active Detector name.', False, False)], indent=True)
amp([('Charts Row: ', True, False), ('Three Chart.js visualizations: a line chart for log volume over 20 seconds, a doughnut chart for detector usage distribution (Static red, Adaptive orange, ML blue), and a doughnut chart for severity distribution (High red, Medium orange, Low green).', False, False)], indent=True)
amp([('Current Log Display: ', True, False), ('Shows the current log being processed in monospace font, with the detector used and selection reason.', False, False)], indent=True)
amp([('Recent Anomalies Table: ', True, False), ('Displays timestamp, truncated log message, responsible detector, and color-coded severity for the 10 most recent anomalies.', False, False)], indent=True)
amp([('Connection Status: ', True, False), ('Green "Connected" or red "Disconnected" indicator based on WebSocket state.', False, False)], indent=True)
img("A screenshot-style mockup of the Cloud Log Anomaly Detection Dashboard. Show a clean web interface with: header 'Cloud Log Anomaly Detection' with green 'Connected' badge; five stat boxes (Logs/sec: 5, Anomalies: 23, High: 8, Templates: 45, Detector: Adaptive); three charts (line chart, detector doughnut, severity doughnut); current log display; recent anomalies table. White cards on light gray background, modern minimalistic design.")

hsty('3.5.3 Real-Time Data Flow', level=3)
ap('The data flow follows an event-driven pipeline: Kafka Producer publishes to "raw-logs" \u2192 backend consumer thread polls messages \u2192 DrainParser extracts templates \u2192 DynamicDecisionEngine detects anomalies \u2192 statistics accumulated and emitted via WebSocket at 1-second intervals \u2192 frontend Socket.IO client receives "update" events \u2192 handler updates all DOM elements, Chart.js visualizations, and anomaly table. This achieves near-real-time visualization with approximately one-second latency.', indent=True)

hsty('3.5.4 System Startup Automation', level=3)
ap('The startup is automated through start_system.ps1 which launches four services in dependency order: (1) Zookeeper (wait 15s), (2) Kafka broker (wait 20s), (3) Dashboard server via dashboard_server.py (wait 5s), (4) Kafka Producer via producer.py (wait 3s). Each service launches in a separate PowerShell terminal window. The script then opens http://localhost:5000 in the default browser. Total startup time: approximately 43 seconds.', indent=True)

hsty('3.5.5 Evaluation and Benchmarking Scripts', level=3)
ap('Two evaluation scripts enable systematic assessment. The evaluation.py script loads 500 logs per dataset (BGL, HDFS, Linux), evaluates all four detection modes (Static, Adaptive, ML, Dynamic), and reports detection rate, execution time, per-detector usage distribution, and ML avoidance rate\u2014directly addressing the three research questions. The benchmark.py script evaluates the three individual detectors on 1,000 logs per dataset, producing comparison tables with anomaly counts, detection rates, and severity breakdowns. These scripts provide the quantitative evidence for Chapter 5\u2019s analysis.', indent=True)

# ===== Summary =====
hsty('3.6 Chapter Summary', level=2)
ap('This chapter has presented a comprehensive description of the Cloud Log Anomaly Detection System implementation, covering five major areas: system architecture and technology stack, data ingestion and preprocessing pipeline, anomaly detection modules, decision engine and dynamic detector switching, and real-time monitoring dashboard.', indent=True)
ap('The system architecture follows a modular, event-driven design built on Apache Kafka for reliable streaming, Drain3 for online log parsing, TensorFlow/Keras for deep learning detection, and Flask-SocketIO for real-time visualization. The three detectors\u2014Static (rule-based), Adaptive (statistical ensemble with majority voting), and ML (LSTM Autoencoder with reconstruction error)\u2014each target different anomaly classes at different computational costs.', indent=True)
ap('The Dynamic Decision Engine represents the central innovation, implementing intelligent per-log detector selection through three cascading rules: error keywords trigger the Static Detector, novel templates trigger the ML Detector, and remaining logs use the Adaptive Detector. This avoids approximately 85\u201395% of ML invocations, significantly reducing overhead while maintaining comprehensive detection coverage. The real-time dashboard provides immediate visibility into operation, enabling operators to monitor performance, observe switching behavior, and review anomaly events.', indent=True)
ap('The implementation described in this chapter forms the foundation for the experimental evaluation presented in Chapter 5, where detection performance, computational efficiency, and dynamic switching behavior are systematically assessed across multiple heterogeneous log datasets.', indent=True)

# Save
doc.save(r'd:\cloud-log-anomaly\Chapter_3_Implementation.docx')
print('Chapter 3 Implementation document saved successfully!')
