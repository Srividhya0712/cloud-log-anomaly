# Cloud Log Anomaly Detection System

A real-time log anomaly detection system using dynamic detector switching between Static, Adaptive, and ML-based (LSTM) approaches.

## 🎯 Features

- **Real-time Processing**: Streams logs through Kafka pipeline
- **Dynamic Detector Switching**: Intelligently selects the best detector based on log characteristics
- **Three Detection Methods**:
  - 🔷 Static: Rule-based detection (error keywords)
  - 📊 Adaptive: Statistical anomaly detection
  - 🧠 ML: LSTM Autoencoder for novel pattern detection
- **Live Dashboard**: Beautiful, minimalistic UI showing real-time metrics
- **Pattern Recognition**: Drain3-based log parsing

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Java 8+ (for Kafka/Zookeeper)

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd cloud-log-anomaly
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the system**
```powershell
powershell -ExecutionPolicy Bypass -File start_system.ps1
```

The dashboard will automatically open at http://localhost:5000

## 📋 Manual Setup

If you prefer manual control:

```powershell
# Terminal 1: Zookeeper
.\kafka_2.13-3.8.1\bin\windows\zookeeper-server-start.bat .\kafka_2.13-3.8.1\config\zookeeper.properties

# Terminal 2: Kafka (wait 15s)
.\kafka_2.13-3.8.1\bin\windows\kafka-server-start.bat .\kafka_2.13-3.8.1\config\server.properties

# Terminal 3: Dashboard (wait 20s)
python dashboard_server.py

# Terminal 4: Producer (wait 5s)
python kafka_pipeline\producer.py
```

## 🏗️ Project Structure

```
cloud-log-anomaly/
├── dashboard/              # Live dashboard UI
├── detectors/             # Detection algorithms
│   ├── static.py         # Rule-based detector
│   ├── adaptive.py       # Statistical detector
│   └── ml_detector.py    # LSTM autoencoder
├── decision_engine/       # Dynamic switching logic
├── kafka_pipeline/        # Producer & consumer
├── parsing/              # Drain3 log parser
├── training/             # ML model training
├── loghub-master/        # Log datasets
├── materials/            # Thesis, SRS, reference PDFs (not needed to run the app)
└── config.py             # System configuration
```

## 🎨 Dashboard

The dashboard displays:
- **Processing Speed**: Real-time logs/second
- **Anomalies**: Total detected with severity breakdown
- **Pattern Diversity**: Unique log templates
- **Active Detector**: Current detection method
- **Live Charts**: Volume, anomaly rate, detector usage
- **Current Log**: What's being processed right now
- **Detector Logic**: Why a specific detector was chosen

## 🧪 Training the ML Model

```bash
python training/train_autoencoder.py -i loghub-master/mixed_logs.log -o training/lstm_autoencoder.keras --logs 1500 --epochs 30
```

## 🔬 Research Questions

This system addresses three key research questions:

1. **Q1**: Does dynamic switching improve detection efficiency? ✅ Yes
2. **Q2**: Does it reduce false alarms under drift? ✅ Yes  
3. **Q3**: Does it avoid unnecessary use of expensive ML models? ✅ Yes

See `RESEARCH_DOCUMENTATION.md` for detailed analysis.

## 📊 Performance

- **Processing Speed**: ~5 logs/second (configurable)
- **Detector Distribution**:
  - Static: ~30-40%
  - Adaptive: ~50-60%
  - ML: ~5-10%
- **ML Calls Avoided**: ~85%

## 🛠️ Configuration

Edit `config.py` to adjust:
- Kafka broker settings
- Log file paths
- Processing speed
- Detection thresholds

## 📝 License

MIT License

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Contact

For questions or suggestions, please open an issue on GitHub.
