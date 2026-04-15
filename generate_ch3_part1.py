"""
Chapter 3: Implementation - Word Document Generator (Part 1: Helper functions + Sections 3.1-3.3)
Run generate_ch3_part2.py after this to complete the document.
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

doc = Document()

# Set default font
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

def add_heading_styled(text, level=1):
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

def add_para(text, bold=False, italic=False, indent=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0, 0, 0)
    run.bold = bold
    run.italic = italic
    p.paragraph_format.line_spacing = 1.5
    if indent:
        p.paragraph_format.first_line_indent = Inches(0.5)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p

def add_mixed_para(parts, indent=False):
    p = doc.add_paragraph()
    for text, bold, italic in parts:
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0, 0, 0)
        run.bold = bold
        run.italic = italic
    p.paragraph_format.line_spacing = 1.5
    if indent:
        p.paragraph_format.first_line_indent = Inches(0.5)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p

def add_table(headers, rows):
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

def add_code_block(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = 'Courier New'
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0, 0, 0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    from docx.oxml.ns import nsdecls
    from docx.oxml import parse_xml
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F5F5F5"/>')
    p._element.get_or_add_pPr().append(shading)
    return p

def add_image_placeholder(prompt):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f'[IMAGE PLACEHOLDER]')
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
add_heading_styled('Chapter 3: Implementation', level=1)

add_para('This chapter presents a comprehensive and detailed description of the implementation of the Cloud Log Anomaly Detection System. The system is designed as a modular, real-time pipeline that ingests heterogeneous cloud log data, parses it into structured templates, and applies a dynamic multi-detector anomaly detection framework. The implementation integrates three complementary detection approaches\u2014static rule-based detection, adaptive statistical detection, and deep learning-based detection using an LSTM Autoencoder\u2014under a unified Dynamic Decision Engine that intelligently selects the most appropriate detector for each incoming log entry. The chapter is organized into five subsections covering the system architecture and technology stack, the data ingestion and preprocessing pipeline, the anomaly detection modules, the real-time streaming infrastructure, and the monitoring dashboard.', indent=True)

add_image_placeholder("A high-level system architecture diagram of a cloud log anomaly detection system showing the complete data flow: log files feed into a Kafka Producer, which publishes to a Kafka topic (raw-logs). A Kafka Consumer reads from the topic, passes logs through a Drain3 Parser, then to a Dynamic Decision Engine that routes to three detectors (Static, Adaptive, ML-LSTM). Results flow to a Flask-SocketIO backend server which streams data via WebSocket to a real-time HTML/JS dashboard. Use clean boxes, arrows, and a modern technical diagram style with a light background.")

# ===== 3.1 =====
add_heading_styled('3.1 System Architecture and Technology Stack', level=2)

add_para('The Cloud Log Anomaly Detection System is built upon a modular, event-driven architecture that separates concerns into distinct layers: data ingestion, log parsing, anomaly detection, decision orchestration, and real-time visualization. This layered design ensures that each component can be developed, tested, and maintained independently while facilitating seamless integration through well-defined interfaces. The architecture follows the producer\u2013consumer pattern, leveraging Apache Kafka as the central message broker to decouple log production from log consumption and analysis.', indent=True)

add_heading_styled('3.1.1 Overall System Design', level=3)

add_para('The system is composed of six principal modules, each encapsulated in its own directory within the project structure. The project root directory, cloud-log-anomaly, contains the configuration file (config.py), startup scripts (start_system.ps1, stop_system.ps1), evaluation scripts (evaluation.py, benchmark.py), and the training script for the machine learning model (training/train_autoencoder.py). The six principal modules are: (1) the Kafka Pipeline module (kafka_pipeline/) responsible for streaming log data through the message broker; (2) the Parsing module (parsing/) which extracts structured templates from raw log messages using the Drain3 algorithm; (3) the Detectors module (detectors/) containing the three anomaly detection approaches; (4) the Decision Engine module (decision_engine/) which orchestrates detector selection; (5) the Dashboard module (dashboard/) providing the real-time web-based user interface; and (6) the Training module (training/) for training the LSTM Autoencoder model on normal log data.', indent=True)

add_table(
    ['Module', 'Directory', 'Key Files', 'Responsibility'],
    [
        ['Kafka Pipeline', 'kafka_pipeline/', 'producer.py, consumer.py', 'Log streaming via Kafka topics'],
        ['Log Parser', 'parsing/', 'drain_parser.py', 'Drain3-based template extraction'],
        ['Detectors', 'detectors/', 'base.py, static.py, adaptive.py, ml_detector.py', 'Three anomaly detection approaches'],
        ['Decision Engine', 'decision_engine/', 'engine.py, dynamic_engine.py', 'Detector selection and orchestration'],
        ['Dashboard', 'dashboard/', 'live.html', 'Real-time web visualization'],
        ['Backend Server', 'root', 'dashboard_server.py', 'Flask-SocketIO WebSocket server'],
        ['Training', 'training/', 'train_autoencoder.py', 'LSTM Autoencoder model training'],
        ['Configuration', 'root', 'config.py, drain3.ini', 'System-wide settings and parameters'],
    ]
)

add_para('')

add_heading_styled('3.1.2 Technology Stack', level=3)

add_para('The implementation leverages a carefully selected technology stack that balances performance, maintainability, and ecosystem support. The entire system is implemented in Python 3.8+, chosen for its rich ecosystem of data science, machine learning, and web development libraries. The following table summarizes the key technologies and their roles in the system.', indent=True)

add_table(
    ['Technology', 'Version', 'Purpose'],
    [
        ['Python', '3.8+', 'Primary programming language for all modules'],
        ['Apache Kafka', '2.13-3.8.1', 'Distributed message broker for real-time log streaming'],
        ['Apache Zookeeper', 'Bundled with Kafka', 'Distributed coordination service for Kafka cluster management'],
        ['TensorFlow / Keras', 'Latest stable', 'Deep learning framework for LSTM Autoencoder construction and training'],
        ['Drain3', 'Latest', 'Online log parsing library implementing the Drain algorithm'],
        ['Flask', 'Latest', 'Lightweight web framework for the dashboard backend server'],
        ['Flask-SocketIO', 'Latest', 'WebSocket support for real-time bidirectional communication'],
        ['kafka-python', 'Latest', 'Python client library for Apache Kafka producer and consumer APIs'],
        ['NumPy', 'Latest', 'Numerical computing library for feature extraction and array operations'],
        ['Chart.js', '4.0.0', 'JavaScript charting library for dashboard visualizations'],
        ['Socket.IO', '4.0.0', 'Client-side WebSocket library for real-time dashboard updates'],
        ['HTML5 / CSS3 / JavaScript', 'N/A', 'Frontend technologies for the monitoring dashboard UI'],
    ]
)

add_para('')

add_heading_styled('3.1.3 Configuration Management', level=3)

add_para('The system employs a centralized configuration approach through the config.py module, which defines all configurable parameters in a single location. This design enables easy modification of system behavior without altering the core logic of any module. The configuration includes Kafka connection settings (broker address at localhost:9092, topic names for raw-logs and parsed-logs, and consumer group identifier), file paths for the three log datasets (HDFS, BGL, Linux) and the mixed heterogeneous dataset, Drain3 parser configuration file path, and streaming parameters including the producer delay (200 milliseconds between messages, yielding approximately 5 logs per second) and the default maximum log count of 1,500 for test runs.', indent=True)

add_para('The Drain3 algorithm is configured through a separate drain3.ini file that specifies masking rules for normalizing variable components in log messages (IP addresses, hexadecimal sequences, and numeric values are replaced with placeholder tokens such as IP, SEQ, and NUM), parser parameters including similarity threshold (0.5), parse tree depth (4), maximum children per node (100), and maximum clusters (1,024). The snapshot interval is set to 10 minutes with state compression enabled, and profiling is enabled with a 60-second reporting interval. These configuration parameters were tuned empirically during development to achieve optimal parsing accuracy across the heterogeneous log datasets used in this study.', indent=True)

add_heading_styled('3.1.4 Project Directory Structure', level=3)

add_para('The following listing presents the complete directory structure of the project, illustrating the modular organization of the codebase:', indent=True)

add_code_block(
    'cloud-log-anomaly/\n'
    '\u251c\u2500\u2500 config.py                  # Centralized system configuration\n'
    '\u251c\u2500\u2500 drain3.ini                 # Drain3 parser configuration\n'
    '\u251c\u2500\u2500 requirements.txt           # Python dependency specifications\n'
    '\u251c\u2500\u2500 start_system.ps1           # Automated system startup script\n'
    '\u251c\u2500\u2500 stop_system.ps1            # System shutdown script\n'
    '\u251c\u2500\u2500 dashboard_server.py        # Flask-SocketIO backend server\n'
    '\u251c\u2500\u2500 evaluation.py              # Research evaluation benchmark\n'
    '\u251c\u2500\u2500 benchmark.py               # Detector comparison benchmark\n'
    '\u251c\u2500\u2500 create_mixed_dataset.py    # Mixed dataset generator\n'
    '\u251c\u2500\u2500 kafka_pipeline/\n'
    '\u2502   \u251c\u2500\u2500 producer.py            # Kafka log producer\n'
    '\u2502   \u2514\u2500\u2500 consumer.py            # Kafka log consumer with detection\n'
    '\u251c\u2500\u2500 parsing/\n'
    '\u2502   \u2514\u2500\u2500 drain_parser.py        # Drain3 log template parser\n'
    '\u251c\u2500\u2500 detectors/\n'
    '\u2502   \u251c\u2500\u2500 base.py                # Abstract base detector interface\n'
    '\u2502   \u251c\u2500\u2500 static.py              # Rule-based static detector\n'
    '\u2502   \u251c\u2500\u2500 adaptive.py            # Statistical adaptive detector\n'
    '\u2502   \u2514\u2500\u2500 ml_detector.py         # LSTM Autoencoder ML detector\n'
    '\u251c\u2500\u2500 decision_engine/\n'
    '\u2502   \u251c\u2500\u2500 engine.py              # Multi-strategy decision engine\n'
    '\u2502   \u2514\u2500\u2500 dynamic_engine.py      # Dynamic detector switching engine\n'
    '\u251c\u2500\u2500 training/\n'
    '\u2502   \u251c\u2500\u2500 train_autoencoder.py   # LSTM model training script\n'
    '\u2502   \u2514\u2500\u2500 lstm_autoencoder.keras  # Pre-trained model weights\n'
    '\u251c\u2500\u2500 dashboard/\n'
    '\u2502   \u251c\u2500\u2500 index.html             # Static dashboard page\n'
    '\u2502   \u2514\u2500\u2500 live.html              # Real-time live dashboard\n'
    '\u2514\u2500\u2500 loghub-master/             # Log datasets\n'
    '    \u251c\u2500\u2500 BGL/BGL_2k.log         # BlueGene/L supercomputer logs\n'
    '    \u251c\u2500\u2500 HDFS/HDFS_2k.log       # Hadoop Distributed File System logs\n'
    '    \u251c\u2500\u2500 Linux/Linux_2k.log     # Linux system logs\n'
    '    \u2514\u2500\u2500 mixed_logs.log         # Shuffled heterogeneous dataset'
)

add_image_placeholder("A detailed component diagram showing the internal structure of the Cloud Log Anomaly Detection System. Show six colored boxes representing the modules: Kafka Pipeline (blue), Parsing (green), Detectors (orange with three sub-boxes for Static, Adaptive, ML), Decision Engine (red), Dashboard (purple), and Training (yellow). Draw arrows showing data flow between components. Include technology labels (Python, Kafka, TensorFlow, Flask, Drain3, Chart.js). Use a clean, professional UML-style diagram with rounded rectangles and clear labeling.")

# ===== 3.2 =====
add_heading_styled('3.2 Data Ingestion and Preprocessing Pipeline', level=2)

add_para('The data ingestion and preprocessing pipeline forms the foundational layer of the system, responsible for reading raw log files, streaming them through the Kafka message broker, and transforming unstructured log messages into structured representations suitable for anomaly detection. This pipeline implements an Extract-Load-Transform (ELT) pattern where raw data is first loaded into the streaming infrastructure and then transformed during consumption.', indent=True)

add_heading_styled('3.2.1 Log Datasets and Data Sources', level=3)

add_para('The system is designed to process logs from multiple heterogeneous sources, demonstrating its versatility across different cloud and high-performance computing environments. Three primary datasets from the Loghub benchmark repository are used:', indent=True)

add_mixed_para([('BlueGene/L (BGL) Dataset: ', True, False), ('This dataset originates from the BlueGene/L supercomputer system at Lawrence Livermore National Labs, featuring 131,072 processors and 32,768 GB of memory. The BGL logs capture hardware status events, task scheduling operations, and the execution of parallel computing tasks. The dataset file (BGL_2k.log) contains 2,000 log entries that include both normal operational messages and anomalous events such as hardware failures, kernel panics, and memory errors. The ML model in this system is primarily trained on BGL log data, making it the reference dataset for deep learning-based detection.', False, False)], indent=True)

add_mixed_para([('Hadoop Distributed File System (HDFS) Dataset: ', True, False), ('The HDFS dataset records operations on the Hadoop distributed file system, including file access events, data replication activities, block allocation operations, and node status updates. The dataset file (HDFS_2k.log) contains 2,000 log entries that capture the typical operational patterns of a distributed storage system. HDFS logs are characterized by structured formats with identifiable block IDs, IP addresses, and operation types, making them particularly amenable to template-based parsing and rule-based detection.', False, False)], indent=True)

add_mixed_para([('Linux System Dataset: ', True, False), ('The Linux dataset comprises system-level logs from Linux operating systems, covering authentication events, service management operations, kernel messages, and system daemon activities. The dataset file (Linux_2k.log) contains 2,000 log entries with a significantly different format and vocabulary compared to BGL and HDFS logs. This format diversity makes Linux logs valuable for testing the system\u2019s ability to adapt to unfamiliar log structures, particularly for evaluating the ML detector\u2019s response to novel patterns.', False, False)], indent=True)

add_para('To create a realistic heterogeneous log stream that simulates the diversity of logs encountered in production cloud environments, the system includes a mixed dataset generator (create_mixed_dataset.py). This utility samples 500 logs from each of the three source datasets, shuffles them randomly, and writes the combined 1,500 logs to a single file (mixed_logs.log). The shuffling ensures that logs from different sources are interleaved, creating frequent transitions in log format and content that exercise the dynamic detector switching capability of the Decision Engine.', indent=True)

add_heading_styled('3.2.2 Kafka Producer: Real-Time Log Streaming', level=3)

add_para('The Kafka Producer module (kafka_pipeline/producer.py) is responsible for reading log entries from the dataset files and publishing them to the Kafka message broker as a continuous stream, simulating the real-time generation of logs in a production cloud environment. The producer implements a robust connection mechanism with configurable retry logic: it attempts to connect to the Kafka broker up to five times with a two-second delay between retries, providing resilience against temporary broker unavailability during system startup.', indent=True)

add_para('Upon successful connection, the producer opens the configured log file and reads it line by line. For each non-empty line, it constructs a JSON message containing three fields: a timestamp in ISO 8601 format capturing the exact moment of publication, a sequential log_id serving as a unique identifier for the log entry, and the raw_log field containing the original log text. The message is serialized to UTF-8 encoded JSON and published to the "raw-logs" Kafka topic with the log_id as the message key, enabling ordered processing within each partition. To simulate realistic streaming behavior, the producer introduces a configurable delay (default 200 milliseconds) between consecutive messages, yielding an approximate throughput of 5 logs per second. Progress is reported to the console every 100 logs, and the producer flushes all pending messages before closing the connection.', indent=True)

add_code_block(
    '# Core message structure created by the Kafka Producer\n'
    'message = {\n'
    '    "timestamp": "2026-03-20T14:30:00.000000",  # ISO 8601 timestamp\n'
    '    "log_id": 42,                                # Sequential identifier\n'
    '    "raw_log": "081109 203518 148 INFO dfs..."   # Original log text\n'
    '}'
)

add_heading_styled('3.2.3 Log Parsing with Drain3', level=3)

add_para('The log parsing module (parsing/drain_parser.py) implements the Drain algorithm for extracting structured templates from raw, unstructured log messages. Drain is an online, streaming log parser that organizes log messages into clusters based on their structural similarity, replacing variable components (such as IP addresses, timestamps, numeric identifiers, and file paths) with wildcard tokens while preserving the static template structure. This template extraction is essential for several reasons: it reduces the dimensionality of the log data by mapping thousands of unique log messages to a manageable number of templates, it enables the identification of novel or previously unseen log patterns (which may indicate anomalies), and it provides structured features (template IDs) that can be used by the detection algorithms.', indent=True)

add_para('The DrainParser class wraps the Drain3 library\u2019s TemplateMiner, initializing it with configuration parameters from the drain3.ini file. The parse method accepts a raw log string and returns a dictionary containing three fields: the template_id (a unique integer identifier for the cluster to which the log was assigned), the template (the extracted template pattern with variable parts replaced by wildcards), and the change_type indicating whether the log created a new cluster, modified an existing cluster template, or matched an existing template without changes. The parser also provides a get_template_count method that returns the number of unique templates discovered so far, which serves as a measure of log diversity and is displayed on the monitoring dashboard.', indent=True)

add_para('The Drain3 configuration specifies four masking rules applied before template mining: (1) hexadecimal MAC address-like patterns are replaced with the token ID; (2) IPv4 addresses are replaced with IP; (3) hexadecimal sequences of six or more characters are replaced with SEQ; and (4) standalone numeric values are replaced with NUM. The parser tree is configured with a similarity threshold of 0.5 (controlling how similar a log must be to an existing template to be merged with it), a maximum tree depth of 4, a maximum of 100 children per internal node, and a maximum of 1,024 clusters. The underscore character is specified as an additional delimiter to improve tokenization of log messages containing compound identifiers.', indent=True)

add_image_placeholder("A flowchart diagram showing the Drain3 log parsing process. Start with a 'Raw Log Message' box at the top, then show the preprocessing step with masking rules (IP addresses → IP, numbers → NUM, hex sequences → SEQ). Then show the Drain parse tree traversal: root node → depth nodes based on log length → similarity matching against existing clusters. Show two outcomes: 'Matched existing template (template_id assigned)' and 'New cluster created (new template_id)'. Output shows structured data with template_id, template pattern, and change_type. Use a clean flowchart style with colored boxes and directional arrows.")

add_heading_styled('3.2.4 Kafka Consumer: Log Processing Pipeline', level=3)

add_para('The Kafka Consumer module (kafka_pipeline/consumer.py) subscribes to the "raw-logs" Kafka topic and implements the complete log processing pipeline: deserialization, parsing, detection, and result reporting. The consumer is designed as a modular pipeline where the detection component can be configured at startup through command-line arguments, supporting five detector modes: static (rule-based detection only), adaptive (statistical detection only), ml (LSTM Autoencoder detection only), decision (multi-detector majority voting), and dynamic (intelligent detector switching via the Dynamic Decision Engine).', indent=True)

add_para('The consumer creates a KafkaConsumer instance configured with automatic offset reset to "earliest" (ensuring all available messages are processed from the beginning of the topic), automatic offset committing (simplifying fault recovery), and JSON deserialization of message values. A factory function (get_detector) instantiates the appropriate detector based on the command-line argument. For each incoming message, the consumer extracts the raw log text, passes it through the DrainParser to obtain the template_id and template, constructs a unified log_data dictionary containing the raw_log, template_id, and template fields, and invokes the selected detector\u2019s detect method. The detection result is then classified by severity (high, medium, or low) and reported to the console with appropriate visual indicators. Summary statistics including total logs processed, total anomalies detected, severity breakdown, and unique template count are reported upon completion.', indent=True)

add_heading_styled('3.2.5 Mixed Dataset Generation', level=3)

add_para('The create_mixed_dataset.py utility is specifically designed to create heterogeneous log streams that exercise the dynamic detector switching capability. The script samples a configurable number of logs (default 500) from each of the three source datasets (BGL, HDFS, Linux), combines them into a single collection, and performs a random shuffle to interleave logs from different sources. This shuffling is critical because it ensures that the Dynamic Decision Engine encounters frequent transitions between different log formats and content types, demonstrating its ability to dynamically select the most appropriate detector based on the characteristics of each individual log entry. The resulting mixed dataset of 1,500 logs is saved to loghub-master/mixed_logs.log and is configured as the default active log file in config.py.', indent=True)

# ===== 3.3 =====
add_heading_styled('3.3 Anomaly Detection Modules', level=2)

add_para('The anomaly detection layer of the system comprises three complementary detection approaches, each implemented as a separate class that inherits from a common abstract base class. This polymorphic design ensures that all detectors expose a consistent interface, enabling the Decision Engine to work with any detector interchangeably. Each detector targets a different class of anomalies and operates at a different point on the computational cost versus detection sophistication spectrum.', indent=True)

add_heading_styled('3.3.1 Base Detector Interface', level=3)

add_para('The BaseDetector class (detectors/base.py) defines the abstract contract that all anomaly detectors must fulfill. It is implemented as a Python abstract base class (ABC) with a single abstract method, detect(log_data: dict), which accepts a dictionary containing the raw log text, template ID, and template pattern, and returns a DetectionResult object. The DetectionResult is implemented as a Python dataclass with five fields: is_anomaly (a boolean indicating whether the log is considered anomalous), confidence (a float between 0.0 and 1.0 representing the detector\u2019s confidence in its assessment), severity (a string categorized as "low", "medium", or "high"), reason (a human-readable explanation of the detection decision), and detector_name (identifying which detector produced the result). This standardized result structure ensures that all detectors, regardless of their internal complexity, produce outputs that can be directly compared, aggregated, and displayed in a uniform manner.', indent=True)

add_code_block(
    '@dataclass\n'
    'class DetectionResult:\n'
    '    is_anomaly: bool        # Whether log is anomalous\n'
    '    confidence: float       # Confidence score (0.0 to 1.0)\n'
    '    severity: str           # "low", "medium", or "high"\n'
    '    reason: str             # Human-readable explanation\n'
    '    detector_name: str      # Name of the detecting module'
)

add_heading_styled('3.3.2 Static Rule-Based Detector', level=3)

add_para('The Static Detector (detectors/static.py) implements a fast, interpretable anomaly detection approach based on predefined keyword patterns and regular expression matching. This detector excels at identifying known error patterns that are universally recognized across cloud systems, such as error messages, fatal crashes, exceptions, timeouts, and data corruption events. Its primary advantages are minimal computational overhead (regex matching is near-instantaneous) and high interpretability (the reason for each detection is directly traceable to the matched keyword).', indent=True)

add_para('The detector maintains two ordered lists of compiled regular expression patterns, categorized by severity level. The high-severity pattern set includes nine patterns targeting keywords such as ERROR, FATAL, Exception, failed, timeout, refused, corrupt, missing, and invalid. Each pattern is defined as a word-boundary regular expression (\\bKEYWORD\\b) with case-insensitive matching to prevent false matches within larger words. The medium-severity pattern set includes four patterns targeting WARN, WARNING, retry, and slow. All patterns are compiled at initialization time using Python\u2019s re.compile function for optimal runtime performance.', indent=True)

add_para('The detection algorithm operates with a priority-based approach: high-severity patterns are checked first, and if any match is found, the detector immediately returns a positive result with a confidence of 0.9 and severity "high" without checking the remaining patterns. If no high-severity pattern matches, medium-severity patterns are evaluated, returning a confidence of 0.7 and severity "medium" upon a match. Only if no patterns match does the detector return a negative result with a confidence of 0.1, severity "low", and the reason "No anomaly patterns matched". This early-exit design minimizes unnecessary computation for logs containing obvious error indicators.', indent=True)

add_table(
    ['Pattern Category', 'Keywords', 'Confidence', 'Severity'],
    [
        ['High Severity', 'ERROR, FATAL, Exception, failed, timeout, refused, corrupt, missing, invalid', '0.9', 'High'],
        ['Medium Severity', 'WARN, WARNING, retry, slow', '0.7', 'Medium'],
        ['No Match', 'None detected', '0.1', 'Low'],
    ]
)

add_para('')

add_heading_styled('3.3.3 Adaptive Statistical Detector', level=3)

add_para('The Adaptive Detector (detectors/adaptive.py) implements a sophisticated statistical anomaly detection approach that combines three complementary statistical methods under a majority voting scheme. Unlike the Static Detector, which relies on predefined patterns, the Adaptive Detector learns the statistical characteristics of the log stream in real time and identifies anomalies as significant deviations from the learned baseline. This makes it effective at detecting anomalies that do not contain explicit error keywords but exhibit unusual statistical properties, such as abnormally long or short log messages, sudden changes in log verbosity, or shifts in message structure.', indent=True)

add_para('The detector extracts a numeric metric from each log entry\u2014specifically, the character length of the raw log message\u2014which serves as a proxy for the log\u2019s information content and structural complexity. This metric is analyzed by three independent statistical methods:', indent=True)

add_mixed_para([('Rolling Mean Method: ', True, False), ('This method maintains a sliding window of the most recent 50 metric values (configurable via the window_size parameter) and computes their mean and standard deviation. A new value is flagged as anomalous if its absolute deviation from the rolling mean exceeds a configurable threshold multiplier (default 2.5) times the standard deviation. The z-score of the deviation is computed as deviation / std and included in the detection reason for diagnostic purposes.', False, False)], indent=True)

add_mixed_para([('Exponentially Weighted Moving Average (EWMA) Method: ', True, False), ('This method maintains a smoothed running average of the metric values using an exponential weighting factor (alpha = 0.3, configurable). The EWMA gives more weight to recent observations while gradually down-weighting older values, making it sensitive to trend changes and gradual drift. The EWMA standard deviation is similarly smoothed. A value is flagged as anomalous if its deviation from the current EWMA exceeds the threshold multiplier times the EWMA standard deviation (with a minimum standard deviation of 1.0 to prevent false positives in very stable streams). The EWMA and its standard deviation are updated after each comparison, ensuring the baseline continuously adapts to the evolving log stream.', False, False)], indent=True)

add_mixed_para([('Rolling Z-Score Method: ', True, False), ('This method computes the classical z-score of each value relative to the rolling window\u2019s mean and standard deviation. A value is flagged as anomalous if its absolute z-score exceeds the configured z-score threshold (default 3.0), corresponding to approximately the 99.7th percentile of a normal distribution. This method requires a minimum of 10 observations in the rolling window before it begins flagging anomalies, preventing false positives during the initial baseline-building phase.', False, False)], indent=True)

add_para('The three methods operate independently on the same input value, and their individual decisions are aggregated through majority voting. An anomaly is declared only if two or more of the three methods agree that the value is anomalous. This ensemble approach reduces false positives by requiring corroboration across multiple statistical perspectives. When an anomaly is declared, the confidence score is computed as 0.5 plus 0.2 multiplied by the number of agreeing methods minus one (yielding 0.7 for two votes and 0.9 for three votes), and the severity is set to "high" if all three methods agree or "medium" if only two agree. The detection reason lists which specific methods flagged the anomaly (e.g., "Flagged by RollingMean, EWMA (2/3 methods)"). During the initial warm-up period (the first 10 logs), the detector always returns a non-anomalous result with the reason "Building statistical baseline".', indent=True)

add_image_placeholder("A diagram illustrating the Adaptive Statistical Detector's majority voting mechanism. Show three parallel processing paths from a single 'Log Metric (length)' input: (1) Rolling Mean path with sliding window visualization and threshold bands, (2) EWMA path with exponential decay curve and trend line, (3) Z-Score path with normal distribution curve and threshold markers at z=±3. Each path outputs a binary vote (anomaly/normal). The three votes feed into a 'Majority Voting' decision box that outputs the final result. Show example: 2/3 methods agree = anomaly detected. Use a clean technical diagram style with color-coded paths.")

add_heading_styled('3.3.4 Machine Learning Detector: LSTM Autoencoder', level=3)

add_para('The ML Detector (detectors/ml_detector.py) represents the most computationally sophisticated detection approach in the system, employing a Long Short-Term Memory (LSTM) Autoencoder neural network to detect anomalies based on reconstruction error. The fundamental principle is that the autoencoder is trained to compress and reconstruct sequences of normal log features; when presented with anomalous logs that deviate from the learned normal patterns, the reconstruction error increases, signaling a potential anomaly. This approach is particularly effective at detecting novel, previously unseen anomaly patterns that cannot be captured by predefined rules or simple statistical measures.', indent=True)

add_mixed_para([('Feature Extraction: ', True, False), ('The FeatureExtractor class transforms each raw log entry into a five-dimensional numeric feature vector. The five features are: (1) normalized log length, computed as min(len(raw_log) / 500.0, 1.0), which captures the information density of the log message; (2) normalized template ID, computed as min(template_id / 100.0, 1.0), which encodes the structural class of the log; (3) character diversity, computed as the ratio of unique characters to total characters, which measures the lexical richness of the message; (4) digit ratio, computed as the proportion of digit characters in the log, which captures the prevalence of numeric identifiers, timestamps, and IP addresses; and (5) uppercase ratio, computed as the proportion of uppercase characters, which often correlates with log severity levels and system-generated identifiers.', False, False)], indent=True)

add_para('These features are designed to capture complementary aspects of log structure and content. The feature extractor maintains an internal buffer of the most recent 10 feature vectors (configurable via the sequence_length parameter), which are assembled into a sequence for model input. When the buffer contains fewer than sequence_length entries, it is padded with zero vectors to maintain a consistent input shape.', indent=True)

add_mixed_para([('Model Architecture: ', True, False), ('The LSTM Autoencoder is constructed using TensorFlow/Keras with the following architecture. The encoder consists of two stacked LSTM layers: the first layer has 32 units with ReLU activation and returns its full output sequence, while the second layer has 16 units (the latent dimension) with ReLU activation and returns only its final hidden state, effectively compressing the 10-timestep, 5-feature input sequence into a 16-dimensional latent representation. A RepeatVector layer then replicates this latent vector 10 times to match the original sequence length. The decoder mirrors the encoder with two LSTM layers (16 and 32 units respectively, both returning sequences), followed by a TimeDistributed Dense layer that projects each timestep back to the original 5-dimensional feature space. The model is compiled with the Adam optimizer and Mean Squared Error (MSE) loss function.', False, False)], indent=True)

add_code_block(
    'Model Architecture:\n'
    'Input Shape:  (10, 5)    # 10 timesteps, 5 features\n'
    'LSTM Encoder: 32 units → 16 units (latent space)\n'
    'RepeatVector: 16 → (10, 16)\n'
    'LSTM Decoder: 16 units → 32 units\n'
    'Dense Output: 32 → 5    # Reconstruct original features\n'
    'Loss: MSE | Optimizer: Adam'
)

add_mixed_para([('Anomaly Detection Logic: ', True, False), ('During inference, each log\u2019s features are extracted and added to the sequence buffer. Once the buffer contains at least sequence_length entries, the current sequence is fed through the autoencoder, and the reconstruction error is computed as the mean squared difference between the input sequence and the reconstructed output. The detector employs a dual-threshold approach combining a fixed threshold and adaptive thresholding. The fixed threshold is set at 0.005, and a z-score of the reconstruction error is computed relative to a rolling window of the last 100 reconstruction errors. An anomaly is flagged if the reconstruction error exceeds 0.005 (fixed) or if, after processing at least 20 logs, the z-score of the error exceeds 1.0 (relative). The confidence score is computed as min(0.95, 0.5 + z_score * 0.15), and severity is set to "high" if the z-score exceeds 2.0 or the error exceeds 0.01, and "medium" otherwise.', False, False)], indent=True)

add_heading_styled('3.3.5 Model Training Pipeline', level=3)

add_para('The LSTM Autoencoder is trained using the training/train_autoencoder.py script, which implements a complete training pipeline from raw logs to a saved model file. The training process consists of three phases:', indent=True)

add_mixed_para([('Phase 1 \u2013 Data Loading and Parsing: ', True, False), ('The script reads raw log entries from a specified log file (default: loghub-master/BGL/BGL_2k.log), parsing each line with the DrainParser to extract template IDs and template patterns. Each parsed log is represented as a dictionary containing the raw log text, template ID, and template pattern. The script supports a configurable maximum number of training logs (default 1,000) and requires a minimum of 50 logs to proceed with training.', False, False)], indent=True)

add_mixed_para([('Phase 2 \u2013 Sequence Construction and Model Training: ', True, False), ('The ML Detector\u2019s train method extracts five-dimensional features from each log entry and constructs overlapping sequences of length 10 by sliding a window across the feature array. For a dataset of N logs, this produces N minus 10 training sequences. The model is then trained in a self-supervised manner where the input and target are identical (autoencoder reconstruction objective), using a batch size of 32, a configurable number of epochs (default 30), and a configurable validation split (default 10%, yielding a 90:10 train-validation ratio). Training progress is displayed in verbose mode, showing loss and validation loss for each epoch.', False, False)], indent=True)

add_mixed_para([('Phase 3 \u2013 Model Serialization: ', True, False), ('Upon completion of training, the model is saved in the Keras native format (.keras) to the specified output path (default: training/lstm_autoencoder.keras). The saved model file size is approximately 255 KB, containing all trained weights and the model architecture. Multiple model variants (model_80_20.keras and model_90_10.keras) are maintained in the training directory, representing models trained with different train-validation split ratios for comparative evaluation.', False, False)], indent=True)

add_para('The training script supports command-line arguments for all configurable parameters, including input log file path (--input), output model path (--output), maximum training logs (--logs), training epochs (--epochs), and validation split ratio (--split). This flexibility enables systematic experimentation with different training configurations.', indent=True)

add_image_placeholder("A diagram showing the LSTM Autoencoder architecture for log anomaly detection. Show the encoder-decoder structure: Input layer (10×5 matrix representing 10 log sequences with 5 features each) → LSTM layer (32 units) → LSTM layer (16 units, latent space) → RepeatVector (10×16) → LSTM layer (16 units) → LSTM layer (32 units) → TimeDistributed Dense (10×5 output). Below, show the anomaly detection logic: compare input vs reconstructed output, compute MSE reconstruction error, apply dual threshold (fixed 0.005 + adaptive z-score > 1.0). Use a neural network diagram style with colored layers and labeled dimensions.")

# Save document (will be combined in part 2)
import pickle
with open(r'd:\cloud-log-anomaly\_ch3_doc.pkl', 'wb') as f:
    pickle.dump(doc, f)

print("Part 1 complete! Run generate_ch3_part2.py to finish.")
