# Software Requirements Specification (SRS) Document

---

## 1. Title of the Project

**Cloud-Native Real-Time Log Anomaly Detection with Dynamic Detector Switching**

---

## 2. Student Detail

| Roll No. | Name of the Student | Faculty Guide | Industry Guide |
|----------|---------------------|---------------|----------------|
| _[Roll No.]_ | _[Your Name]_ | _[Guide Name]_ | _[If any]_ |

---

## 3. Project Goal

To develop a real-time cloud log anomaly detection system that intelligently switches between Static, Adaptive, and ML-based detectors to maximize detection accuracy while minimizing computational costs. The system proves that dynamic switching outperforms single-detector approaches.

---

## 4. Project Abstract

Cloud applications generate massive log volumes requiring real-time monitoring. Traditional approaches use either rule-based methods (missing novel patterns) or expensive ML models (high computational cost).

This project implements a **Dynamic Decision Engine** with three detection methods: **Static Detector** using keyword pattern matching, **Adaptive Detector** using Rolling Mean, EWMA, and Z-Score with majority voting, and **ML Detector** using LSTM Autoencoder for novel pattern detection.

The dynamic switching algorithm routes logs to optimal detectors: error keywords → Static, novel templates → ML, standard patterns → Adaptive. Built on **Kafka streaming** with **Drain3 parsing**, the system processes ~5 logs/second with a **live dashboard** for monitoring.

Evaluation on BGL, HDFS, and Linux datasets shows **95% ML call reduction** with equivalent accuracy and **20x faster** processing than ML-only approaches.

---

## 5. Literature Review

### 5.1 DeepLog (Du et al., 2017)
Pioneered LSTM-based deep learning for log anomaly detection using log key sequences. Limited by high computational cost for every log.

### 5.2 Drain (He et al., 2017)
Introduced efficient online log parsing using fixed-depth tree structure. Enables real-time template extraction used in this project.

### 5.3 Loghub (He et al., 2020)
Provides comprehensive log datasets (BGL, HDFS, Linux) for benchmarking. Used for training and evaluation in this project.

### 5.4 System Log Analysis for Anomaly Detection (He et al., 2016)
Comparative study of log parsing techniques. Established evaluation metrics adopted in this work.

### 5.5 LogRobust (Zhang et al., 2019)
Attention-based Bi-LSTM robust to vocabulary changes. Inspired the reconstruction-error approach in our ML detector.

### 5.6 Gap Addressed
Existing systems use single detection methods. This project bridges the gap with dynamic switching between multiple detectors based on log characteristics.

---

## 6. Project Flow Analysis

*[Insert System Architecture Diagram Here]*

**Data Flow:** Log Sources (BGL/HDFS/Linux) → Kafka Producer → Raw Logs Topic → Drain3 Parser → Dynamic Decision Engine → Detector Selection (Static/Adaptive/ML) → Detection Result → Live Dashboard

---

## 7. Outcome of the Proposed Project

### 7.1 Expected System Outcomes
We aim to develop a real-time anomaly detection system capable of processing logs at approximately 5 logs/second. The system will implement dynamic detector selection to reduce expensive ML computations and provide a live monitoring dashboard for visualization.

### 7.2 Research Questions to be Validated
**Q1:** Does dynamic switching improve detection efficiency compared to using a single detector?
**Q2:** Does dynamic switching reduce false alarms under concept drift conditions?
**Q3:** Does the system effectively avoid unnecessary use of expensive ML models?

These research questions will be validated through experimental evaluation on multiple datasets (BGL, HDFS, Linux) during the project execution phase.

---

## 8. Functional Requirements

### 8.1 Log Parsing Module
The Drain3-based parser processes raw logs to extract templates, assigns unique template IDs, and calculates features including log length, character diversity, and digit ratios for downstream analysis.

### 8.2 Static Detector Module
Performs regex-based keyword matching for high-severity patterns (ERROR, FATAL, Exception, failed, timeout) and medium-severity patterns (WARN, WARNING). Returns confidence scores with severity classification in under 0.1ms.

### 8.3 Adaptive Detector Module
Implements three statistical methods: Rolling Mean for spike detection, EWMA for trend deviation, and Z-Score for outlier detection. Uses majority voting (2/3 agreement) for final anomaly decision while maintaining a sliding window of recent values.

### 8.4 ML Detector Module
Loads a pre-trained LSTM Autoencoder model trained on BGL data. Extracts 5 features per log, maintains a 10-log sequence buffer, and detects anomalies based on reconstruction error exceeding adaptive thresholds.

### 8.5 Dynamic Decision Engine
Routes logs containing error keywords to Static detector, novel templates (≤3 occurrences) to ML detector, and standard patterns to Adaptive detector. Tracks usage statistics and ML avoidance rates.

### 8.6 Kafka Pipeline
Connects to Kafka broker (localhost:9092), produces logs to 'raw-logs' topic, and consumes logs for real-time processing with configurable delay (default 200ms).

### 8.7 Dashboard Module
Displays real-time processing speed, total anomalies with severity breakdown, detector usage distribution via donut chart, current log being processed, and decision rationale. Supports dark/light themes with WebSocket updates.

---

## 9. Non-Functional Requirements

### 9.1 Performance
Processing latency must average below 10ms per log. Static and Adaptive detectors respond in under 0.1ms, ML detector in under 100ms. System throughput targets 5+ logs/second with dashboard refresh under 1 second.

### 9.2 Scalability
Supports multiple log datasets (3+), enables horizontal Kafka scaling, and handles 1000+ unique templates without degradation.

### 9.3 Reliability
Targets 99% uptime during demos, gracefully handles malformed logs without crashes, and auto-reconnects on Kafka connection loss.

### 9.4 Usability
Dashboard is intuitive for naive users with color-coded severity visualization and customizable dark/light themes.

### 9.5 Security
Operates locally without external data transmission and processes logs in-memory without persistent sensitive storage.

### 9.6 Maintainability
Follows modular architecture with separate detector modules, externalizes configuration in config.py, and includes comprehensive documentation.

---

## 10. Project Deliverables

We aim to deliver a complete Python source code implementation for all detection modules including Static, Adaptive, and ML detectors. We plan to provide a trained LSTM Autoencoder model for novel pattern detection along with a Flask-based live dashboard for real-time monitoring.

Additionally, we aim to deliver comprehensive research documentation validating our approach, a README with quick start guide for easy setup, configuration files for Kafka and Drain3, and benchmark scripts for performance evaluation. The project will also include sample datasets from Loghub (BGL, HDFS, Linux) and automation scripts for system startup.

---

## 11. Technology Used

### 11.1 Backend
**Python 3.8+** for rapid development with rich ML libraries. **TensorFlow/Keras** for LSTM Autoencoder implementation. **Apache Kafka 2.13** for distributed real-time streaming. **Zookeeper** for Kafka coordination. **Drain3** for proven online log parsing.

### 11.2 Frontend
**Flask** with **Flask-SocketIO** for lightweight web server with real-time WebSocket updates. **HTML5/CSS3/JavaScript** for dashboard interface with interactive charts.

### 11.3 Datasets
**Loghub** datasets: BGL (ML training), HDFS (evaluation), Linux (cross-format testing), Mixed (combined for demo).

---

## 12. Sprint Planning

### Sprint 1: Foundation (Weeks 1-3)
Setup project environment, installed Kafka and Zookeeper, integrated Drain3 parser, developed Static detector, built Kafka producer/consumer pipeline, and tested with HDFS logs.

### Sprint 2: Detection Methods (Weeks 4-6)
Implemented Rolling Mean, EWMA, and Z-Score for Adaptive detector with majority voting. Designed LSTM Autoencoder architecture, developed feature extractor, trained model on BGL data, and tuned detection thresholds.

### Sprint 3: Integration (Weeks 7-9)
Designed and implemented Dynamic Decision Engine with routing logic. Built Flask dashboard backend with WebSocket support. Created responsive UI with charts, metrics, and dark/light theme toggle.

### Sprint 4: Evaluation (Weeks 10-12)
Created mixed dataset from multiple sources, ran benchmarks across all datasets, collected research validation metrics, wrote documentation and guides, prepared final demos.

---

*Document Prepared: January 2026 | Status: Completed*
