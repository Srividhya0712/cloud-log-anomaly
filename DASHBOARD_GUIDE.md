# Dashboard Interpretation Guide
## For Viva / Project Presentation

---

## Dashboard Overview

The dashboard visualizes a **real-time cloud log anomaly detection system** with **dynamic detector switching** - the key innovation of this research.

---

## Component-by-Component Explanation

### 1. Header Section
| Element | Meaning |
|---------|---------|
| **Kafka Connected** (green dot) | System is receiving live log stream |
| **Source: HDFS** | Currently processing HDFS cluster logs |
| **LIVE badge** | Real-time processing active |

---

### 2. Metric Cards (Top Row)

| Card | What It Shows | How to Interpret |
|------|--------------|------------------|
| **Logs/Second** | Current ingestion rate | Higher = more load; 0 = no active stream |
| **Templates** | Unique log patterns found by Drain3 | Higher = more diverse logs |
| **Drift** | Pattern stability indicator | None/Low = stable; High = concept drift |
| **Anomalies** | Total anomalies detected | High severity = critical issues |
| **Active Detector** | Currently selected detector | Shows dynamic switching in action |

---

### 3. Charts Row

#### Log Volume Chart
- **X-axis:** Time (last 20 seconds)
- **Y-axis:** Logs per second
- **Interpretation:** Spikes indicate bursts of log activity

#### Template Frequency Chart
- Shows distribution of log templates over time
- **Note:** May be empty if all logs follow similar patterns
- Different lines = different template IDs

#### Anomaly Score Chart
- **Y-axis:** Confidence score (0-1)
- **Red spikes:** Detected anomalies
- **Higher peaks:** More confident detections

---

### 4. Decision Engine Section (KEY INNOVATION)

This section demonstrates **why** dynamic switching is superior.

#### Decision Inputs (Left Panel)
| Input | Meaning |
|-------|---------|
| Log Volume | High/Medium/Low traffic |
| Templates | Pattern diversity level |
| Drift | Whether patterns are changing |
| Error Keywords | Presence of ERROR, FATAL, etc. |

**Active inputs** (highlighted) influenced the detector selection.

#### Decision Flow (Center Panel)
Shows the logic flow:
1. Analyze inputs
2. Apply decision rules
3. Select optimal detector

#### Decision Rule Examples:
- "Error keywords → Static" = Fast keyword matching for known errors
- "Novel pattern → LSTM" = ML for unknown anomalies
- "Standard log → Adaptive" = Statistical analysis for routine logs

#### Timeline (Right Panel)
Shows detector switches over time. Frequent switches = dynamic system responding to changing log characteristics.

---

### 5. Recent Anomalies Table

| Column | Meaning |
|--------|---------|
| Time | When detected |
| Log | Preview of the anomalous log |
| Detector | Which detector found it |
| Severity | High (critical) / Medium (warning) |

---

### 6. Cost Efficiency Section (PROVES RESEARCH VALUE)

#### Detector Usage Donut
Shows percentage split:
- **Static:** Fast keyword matching (~0.05ms/log)
- **Adaptive:** Statistical methods (~0.02ms/log)
- **ML:** LSTM Autoencoder (~89ms/log - expensive!)

#### ML Avoided Percentage
**This is the KEY metric!**
- Shows how much expensive ML computation was avoided
- **94%+ ML avoided** = 94% cost savings

#### Comparison Bars
Visual proof that dynamic switching uses the right detector for each log type.

---

## Common Questions & Answers

### Q: "Why is Logs/Second showing 0?"
**A:** The producer finished sending logs. Run `python kafka_pipeline/producer.py` again to stream more.

### Q: "Why is Template Frequency empty?"
**A:** The logs are homogeneous (similar patterns). With diverse logs (mix BGL + HDFS + Linux), you'd see multiple lines.

### Q: "How does dynamic switching decide which detector to use?"
**A:**
```
IF log contains ERROR/FATAL/WARNING keywords → Static (fast)
ELSE IF template is novel (seen ≤3 times) → ML (accurate)
ELSE → Adaptive (efficient)
```

### Q: "What's the main advantage of your system?"
**A:** Dynamic switching achieves **same detection accuracy** as ML-only approach while **avoiding 94% of expensive ML calls**, reducing processing time by **20x**.

### Q: "Is this real-time?"
**A:** Yes! Logs stream through Apache Kafka, are parsed by Drain3, analyzed by the dynamic engine, and dashboard updates via WebSocket - all in real-time.

---

## Key Metrics to Highlight

| Metric | Value | Significance |
|--------|-------|--------------|
| ML Avoided | 94-97% | Major cost savings |
| Dynamic Speed | ~4.5ms/log | 20x faster than ML-only |
| Detection Rate | Matches best single detector | No accuracy loss |

---

## Demo Script for Viva

1. **Start systems:** Zookeeper → Kafka → Dashboard → Producer
2. **Show live streaming:** Point to Logs/Second updating
3. **Explain anomaly detection:** Show Recent Anomalies table
4. **Highlight dynamic switching:** Watch Active Detector change
5. **Prove efficiency:** Point to 94% ML Avoided in donut chart
6. **Conclude:** "Dynamic switching = same accuracy, 20x faster, 94% cheaper"

---

## Architecture Diagram

```
Log Files → Kafka Producer → Kafka Broker → Dashboard Server
                                                    ↓
                                             Drain3 Parser
                                                    ↓
                                         Dynamic Decision Engine
                                           /       |       \
                                      Static   Adaptive    ML
                                           \       |       /
                                            Detection Result
                                                    ↓
                                           WebSocket → Browser
```
