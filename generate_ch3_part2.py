"""
Chapter 3: Implementation - Word Document Generator (Part 2: Sections 3.4-3.5)
Loads the doc from Part 1 and adds remaining sections, then saves final .docx
"""
import pickle
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

# Load document from Part 1
with open(r'd:\cloud-log-anomaly\_ch3_doc.pkl', 'rb') as f:
    doc = pickle.load(f)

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
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F5F5F5"/>')
    p._element.get_or_add_pPr().append(shading)
    return p

def add_image_placeholder(prompt):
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

# ===== 3.4 =====
add_heading_styled('3.4 Decision Engine and Dynamic Detector Switching', level=2)

add_para('The Decision Engine layer represents the core intellectual contribution of the system\u2019s implementation, providing the intelligence that orchestrates the three anomaly detectors into a cohesive, efficient detection system. Two implementations of the Decision Engine are provided: a multi-strategy ensemble engine (engine.py) that runs all detectors and combines their results, and a dynamic switching engine (dynamic_engine.py) that intelligently selects only the most appropriate single detector for each log entry.', indent=True)

add_heading_styled('3.4.1 Multi-Strategy Decision Engine', level=3)

add_para('The DecisionEngine class (decision_engine/engine.py) implements a traditional ensemble approach where all three detectors are invoked for every log entry, and their results are combined using one of four configurable voting strategies:', indent=True)

add_mixed_para([('Majority Voting Strategy: ', True, False), ('An anomaly is declared if two or more of the three detectors agree that the log is anomalous. The final confidence is set to the maximum confidence among the agreeing detectors, and the severity is set to the highest severity reported by any agreeing detector. This strategy provides a balanced approach that reduces false positives while maintaining good detection coverage.', False, False)], indent=True)

add_mixed_para([('Weighted Voting Strategy: ', True, False), ('Each detector\u2019s vote is weighted according to predefined weights: Static Detector receives a weight of 0.4, Adaptive Detector receives 0.2, and ML Detector receives 0.4. The weighted score is computed as the sum of each detector\u2019s weight multiplied by its confidence score (only if the detector flagged an anomaly). An anomaly is declared if the weighted score exceeds a threshold of 0.35. This strategy allows the system to prioritize the judgments of more reliable detectors.', False, False)], indent=True)

add_mixed_para([('Any Voting Strategy: ', True, False), ('An anomaly is declared if any single detector flags the log as anomalous. This is the most sensitive strategy, minimizing false negatives at the cost of potentially higher false positive rates. It is suitable for high-security environments where missing an anomaly is more costly than investigating false alarms.', False, False)], indent=True)

add_mixed_para([('All Voting Strategy: ', True, False), ('An anomaly is declared only if all three detectors unanimously agree. This is the most conservative strategy, minimizing false positives but potentially missing subtle anomalies that only one or two detectors can recognize.', False, False)], indent=True)

add_table(
    ['Strategy', 'Condition', 'False Positive Rate', 'False Negative Rate', 'Best Use Case'],
    [
        ['Majority', '\u2265 2 detectors agree', 'Low\u2013Medium', 'Low\u2013Medium', 'General-purpose balanced detection'],
        ['Weighted', 'Weighted score \u2265 0.35', 'Configurable', 'Configurable', 'When detector reliability differs'],
        ['Any', 'Any 1 detector flags', 'Higher', 'Very Low', 'Security-critical environments'],
        ['All', 'All 3 detectors agree', 'Very Low', 'Higher', 'Low-noise, high-precision needs'],
    ]
)

add_para('')

add_heading_styled('3.4.2 Dynamic Decision Engine', level=3)

add_para('The DynamicDecisionEngine class (decision_engine/dynamic_engine.py) implements the primary innovation of this system: intelligent, per-log detector selection based on the characteristics of each incoming log entry. Rather than running all three detectors for every log and combining their results, the Dynamic Engine evaluates key features of each log and routes it to the single most appropriate detector. This approach significantly reduces computational overhead by avoiding unnecessary invocations of the expensive ML detector for logs that can be adequately analyzed by simpler methods.', indent=True)

add_para('The detector selection logic follows a three-rule priority cascade:', indent=True)

add_mixed_para([('Rule 1 \u2013 Error Keyword Detection \u2192 Static Detector: ', True, False), ('If the raw log message contains any recognized error keyword (ERROR, FATAL, WARN, WARNING, Exception, failed, timeout, crash, or corrupt), the log is immediately routed to the Static Detector. The rationale is that logs with explicit error indicators can be most efficiently and accurately classified by simple pattern matching, without the overhead of statistical analysis or neural network inference. This rule is evaluated using a single compiled regular expression with word-boundary anchors and case-insensitive matching for optimal performance. Each log routed by this rule increments the ml_calls_avoided counter.', False, False)], indent=True)

add_mixed_para([('Rule 2 \u2013 Novel Template Detection \u2192 ML Detector: ', True, False), ('If the log\u2019s template_id corresponds to a template that has been seen three or fewer times, the log is routed to the ML Detector. The rationale is that novel or rarely seen templates may represent previously unknown anomaly patterns that cannot be detected by predefined rules or statistical baselines. The engine maintains a dictionary (template_counts) that tracks the occurrence count of each template_id. The first three occurrences of any template are considered "novel" and warrant the more sophisticated analysis provided by the LSTM Autoencoder, which can detect subtle deviations from learned normal patterns even in previously unseen log structures.', False, False)], indent=True)

add_mixed_para([('Rule 3 \u2013 Default \u2192 Adaptive Detector: ', True, False), ('If neither Rule 1 nor Rule 2 applies, the log is routed to the Adaptive Detector as the default baseline method. The rationale is that logs with familiar templates and no explicit error keywords represent the "normal" bulk of log traffic and can be efficiently monitored using lightweight statistical methods. This rule also increments the ml_calls_avoided counter, as the ML detector is bypassed.', False, False)], indent=True)

add_image_placeholder("A decision tree flowchart showing the Dynamic Decision Engine's detector selection logic. Start with 'Incoming Log Entry' at the top. First diamond: 'Contains error keywords? (ERROR, FATAL, WARN, etc.)' → Yes: route to 'Static Detector (fast, pattern-based)' in a blue box. No → Second diamond: 'Novel template? (seen ≤ 3 times)' → Yes: route to 'ML Detector (LSTM Autoencoder)' in an orange box. No → route to 'Adaptive Detector (statistical baseline)' in a green box. Each detector box outputs a DetectionResult. Show ML calls avoided counters. Use a clean decision tree style with colored boxes.")

add_heading_styled('3.4.3 Statistics Tracking and Research Metrics', level=3)

add_para('The Dynamic Decision Engine maintains comprehensive statistics to support the research evaluation of the dynamic switching approach. The statistics dictionary tracks the total number of logs processed, the usage count for each detector (Static, Adaptive, ML), the number of anomalies detected by each detector, the cumulative execution time in milliseconds for each detector, and the total number of ML calls avoided. Derived metrics are computed on demand through the get_stats method, including detector usage percentages, the ML avoidance rate (percentage of logs processed without invoking the ML detector), and the average execution time per log for each detector. These metrics directly support the three research questions: Q1 (Does dynamic switching improve detection efficiency?), Q2 (Does it reduce false alarms under drift?), and Q3 (Does it avoid unnecessary use of expensive ML models?).', indent=True)

add_para('Each detection invocation is timed using Python\u2019s time.time() function, and the elapsed time is accumulated per detector. The detection result is enhanced with the detector name prefix in the reason field (e.g., "[Static] Error keyword detected" or "[ML] Reconstruction error: 0.0082"), enabling downstream components such as the dashboard to correctly attribute each detection to the responsible detector and display appropriate switching logic explanations to the user.', indent=True)

add_heading_styled('3.4.4 Comparative Analysis of Engine Approaches', level=3)

add_para('The two Decision Engine implementations represent fundamentally different trade-offs. The multi-strategy ensemble engine (DecisionEngine) provides higher detection confidence through corroboration across multiple detectors but at the cost of running all three detectors for every log, including the computationally expensive ML detector. The dynamic switching engine (DynamicDecisionEngine) sacrifices the multi-detector corroboration for significantly lower computational overhead by routing each log to a single detector. In the typical operating scenario with heterogeneous logs, the dynamic engine routes approximately 30\u201340% of logs to the Static Detector, 50\u201360% to the Adaptive Detector, and only 5\u201310% to the ML Detector, thereby avoiding ML inference for approximately 85\u201395% of all logs. This selective invocation of the ML detector is the primary mechanism by which the system resolves the efficiency\u2013accuracy trade-off identified in the literature review.', indent=True)

# ===== 3.5 =====
add_heading_styled('3.5 Real-Time Dashboard and Monitoring Interface', level=2)

add_para('The monitoring dashboard provides a real-time, web-based interface for observing the system\u2019s operation, tracking anomaly detection performance, and understanding the dynamic detector switching behavior. The dashboard implementation consists of two components: a Flask-SocketIO backend server (dashboard_server.py) that consumes logs from Kafka, runs detection, and streams results via WebSocket, and a responsive HTML/JavaScript frontend (dashboard/live.html) that visualizes the streaming data in real time.', indent=True)

add_heading_styled('3.5.1 Backend Server Architecture', level=3)

add_para('The dashboard backend server (dashboard_server.py) is implemented as a Flask web application enhanced with Flask-SocketIO for WebSocket support, enabling bidirectional real-time communication between the server and connected dashboard clients. The server architecture employs a multi-threaded design with two primary threads: the main thread runs the Flask-SocketIO web server and handles HTTP requests and WebSocket connections, while a dedicated daemon thread runs the Kafka consumer loop that continuously polls for new log messages, processes them through the detection pipeline, and emits results to connected dashboard clients.', indent=True)

add_para('The Kafka consumer loop within the backend server creates a KafkaConsumer configured with automatic offset reset to "latest" (ensuring the dashboard shows only real-time data, not historical logs), JSON deserialization, and a 1,000-millisecond consumer timeout. For each incoming message, the consumer parses the raw log using DrainParser, constructs the log_data dictionary, and invokes the DynamicDecisionEngine\u2019s detect method. The detection result is used to update a global statistics dictionary that maintains the current logs-per-second rate, total template count, total anomaly count, high and medium severity breakdowns, the currently active detector name, the reason for the current detector selection, per-detector usage counts, a list of the 10 most recent anomalies, a timeline of detector switching events, a 20-second history of log volume, and a trail of the 20 most recent anomaly confidence scores.', indent=True)

add_para('The active detector is determined by inspecting the reason prefix in the detection result: reasons beginning with "[Static]" indicate Static Detector usage, "[ML]" indicates ML Detector usage, and "[Adaptive]" indicates Adaptive Detector usage. Detector switching events are tracked and recorded in the timeline when the active detector changes from the previous log. Statistics are emitted to all connected dashboard clients via WebSocket at one-second intervals, synchronized with the logs-per-second calculation cycle.', indent=True)

add_heading_styled('3.5.2 Frontend Dashboard Design', level=3)

add_para('The frontend dashboard (dashboard/live.html) is implemented as a single-page web application using HTML5, CSS3, and vanilla JavaScript, with Chart.js for data visualization and Socket.IO for real-time data reception. The dashboard features a responsive grid layout that adapts to different screen sizes using CSS Grid and media queries.', indent=True)

add_para('The dashboard is organized into five visual sections. The first section is the statistics row, displaying five key performance indicators in a five-column grid: Logs/sec (current processing throughput), Total Anomalies (cumulative anomaly count displayed in red), High Severity (count of high-severity anomalies), Templates (number of unique log templates discovered by Drain3), and Active Detector (the currently selected detector name). The second section is the charts row, containing three Chart.js visualizations in a three-column grid: a line chart showing log volume over the last 20 seconds with a blue gradient fill, a doughnut chart showing detector usage distribution (Static in red, Adaptive in orange, ML in blue), and a doughnut chart showing severity distribution (High in red, Medium in orange, Low in green).', indent=True)

add_para('The third section displays the current log being processed in a monospace font within a shaded container, accompanied by two information fields showing the detector used and the reason for its selection. The fourth section is a table of recent anomalies showing the timestamp, truncated log message, responsible detector, and severity level (color-coded with red for high severity and orange for medium severity) for the 10 most recent anomaly events. The fifth section contains a connection status indicator that displays "Connected" (green) or "Disconnected" (red) based on the WebSocket connection state.', indent=True)

add_image_placeholder("A screenshot-style mockup of the Cloud Log Anomaly Detection Dashboard. Show a clean, minimalistic web interface with: (1) A header 'Cloud Log Anomaly Detection' with a green 'Connected' badge. (2) A row of 5 stat boxes showing: Logs/sec: 5, Total Anomalies: 23, High Severity: 8, Templates: 45, Active Detector: Adaptive. (3) Three charts side by side: a blue line chart showing log volume over time, a doughnut chart showing detector usage (Static 35%, Adaptive 55%, ML 10%), and a doughnut chart showing severity distribution. (4) A current log display box. (5) A recent anomalies table with columns: Time, Log Message, Detector, Severity. Use a modern, clean UI design with white cards on a light gray background.")

add_heading_styled('3.5.3 Real-Time Data Flow', level=3)

add_para('The real-time data flow through the dashboard follows a well-defined event-driven pipeline. When the Kafka Producer publishes a log message to the "raw-logs" topic, the dashboard backend\u2019s consumer thread polls and receives the message. The message is parsed through DrainParser to extract the template, then processed by the DynamicDecisionEngine to detect anomalies and determine which detector was selected. The resulting statistics are accumulated in the global stats dictionary and emitted as a JSON payload via the WebSocket "update" event at one-second intervals. On the frontend, the Socket.IO client receives the "update" event and executes a handler function that updates all DOM elements with the latest statistics, refreshes the Chart.js visualizations with new data points, and updates the anomaly table with any new entries. This pipeline achieves near-real-time visualization with approximately one-second latency from log ingestion to dashboard display.', indent=True)

add_heading_styled('3.5.4 System Startup Automation', level=3)

add_para('The system startup process is automated through a PowerShell script (start_system.ps1) that orchestrates the launch of all required services in the correct dependency order. The script performs four sequential steps with appropriate wait times between each: (1) Start Apache Zookeeper in a new terminal window and wait 15 seconds for it to initialize; (2) Start the Kafka broker server in a new terminal window and wait 20 seconds for it to connect to Zookeeper and be ready to accept connections; (3) Start the Dashboard Backend Server (running dashboard_server.py with Flask-SocketIO) in a new terminal window and wait 5 seconds for it to initialize and connect to Kafka; (4) Start the Kafka Producer (running kafka_pipeline/producer.py) in a new terminal window and wait 3 seconds for it to connect to Kafka and begin streaming logs. Upon successful startup of all four services, the script automatically opens the dashboard URL (http://localhost:5000) in the system\u2019s default web browser. The total startup time from script execution to a fully operational system is approximately 43 seconds (15 + 20 + 5 + 3 seconds of wait times).', indent=True)

add_heading_styled('3.5.5 Evaluation and Benchmarking Scripts', level=3)

add_para('The system includes two dedicated evaluation scripts that enable systematic assessment of detector performance across multiple datasets. The evaluation.py script implements the research evaluation benchmark that directly addresses the three research questions. It loads 500 logs from each of the three datasets (BGL, HDFS, Linux), evaluates each of the four detection modes (Static, Adaptive, ML, and Dynamic) on each dataset, and reports comparative metrics including detection rate, execution time, average time per log, and for the Dynamic Engine, per-detector usage distribution and ML avoidance rate. The benchmark.py script provides a complementary comparison that evaluates the three individual detectors (Static, Adaptive, ML) on 1,000 logs from each dataset, producing comparison tables showing anomaly counts, detection rates, and severity breakdowns across all detector-dataset combinations.', indent=True)

add_para('Together, these evaluation scripts provide the quantitative evidence needed to assess whether the dynamic switching approach achieves its stated objectives of improving detection efficiency, reducing false alarms, and avoiding unnecessary use of expensive ML models. The results from these scripts form the basis of the analysis presented in Chapter 5.', indent=True)

# ===== Summary =====
add_heading_styled('3.6 Chapter Summary', level=2)

add_para('This chapter has presented a comprehensive description of the implementation of the Cloud Log Anomaly Detection System, covering five major areas: the system architecture and technology stack, the data ingestion and preprocessing pipeline, the three anomaly detection modules, the decision engine and dynamic detector switching mechanism, and the real-time monitoring dashboard.', indent=True)

add_para('The system architecture follows a modular, event-driven design built on Apache Kafka for reliable message streaming, the Drain3 algorithm for online log parsing, TensorFlow/Keras for deep learning-based detection, and Flask-SocketIO for real-time web-based visualization. The three anomaly detectors\u2014Static (rule-based), Adaptive (statistical ensemble with majority voting), and ML (LSTM Autoencoder with reconstruction error)\u2014each target a different class of anomalies and operate at different points on the computational cost spectrum.', indent=True)

add_para('The Dynamic Decision Engine represents the central innovation, implementing an intelligent per-log detector selection mechanism that routes each incoming log to the most appropriate detector based on three cascading rules: error keyword presence triggers the fast Static Detector, novel template patterns trigger the sophisticated ML Detector, and all remaining logs are handled by the efficient Adaptive Detector. This dynamic switching approach avoids approximately 85\u201395% of ML detector invocations, significantly reducing computational overhead while maintaining comprehensive anomaly detection coverage. The real-time dashboard provides immediate visibility into the system\u2019s operation, enabling operators to monitor detection performance, observe detector switching behavior, and review recent anomaly events through an intuitive web-based interface.', indent=True)

add_para('The implementation described in this chapter forms the foundation for the experimental evaluation presented in Chapter 5, where the system\u2019s detection performance, computational efficiency, and dynamic switching behavior are systematically assessed across multiple heterogeneous log datasets.', indent=True)

# Save final document
doc.save(r'd:\cloud-log-anomaly\Chapter_3_Implementation.docx')
print('Chapter 3 Implementation document saved successfully!')

# Clean up temp file
import os
os.remove(r'd:\cloud-log-anomaly\_ch3_doc.pkl')
print('Temp file cleaned up.')
