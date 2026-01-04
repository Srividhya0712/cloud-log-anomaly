# Quick Start Guide

## 🚀 Running the Complete System

### Easy Way (Recommended)
**Double-click** `start_system.ps1` or run:
```powershell
powershell -ExecutionPolicy Bypass -File start_system.ps1
```

This will automatically:
1. ✅ Start Zookeeper
2. ✅ Start Kafka Server  
3. ✅ Start Dashboard Server
4. ✅ Start Log Producer
5. ✅ Open dashboard in your browser

---

### Manual Way (Advanced)

If you prefer to start each service manually:

#### Terminal 1: Zookeeper
```powershell
cd d:\cloud-log-anomaly
.\kafka_2.13-3.8.1\bin\windows\zookeeper-server-start.bat .\kafka_2.13-3.8.1\config\zookeeper.properties
```

#### Terminal 2: Kafka Server
*Wait 15 seconds after starting Zookeeper, then:*
```powershell
cd d:\cloud-log-anomaly
.\kafka_2.13-3.8.1\bin\windows\kafka-server-start.bat .\kafka_2.13-3.8.1\config\server.properties
```

#### Terminal 3: Dashboard Server
*Wait 20 seconds after starting Kafka, then:*
```powershell
cd d:\cloud-log-anomaly
python dashboard_server.py
```

#### Terminal 4: Log Producer
*Wait 5 seconds after starting Dashboard, then:*
```powershell
cd d:\cloud-log-anomaly
python kafka_pipeline\producer.py
```

#### Browser
Open: **http://localhost:5000**

---

## 🛑 Stopping the System

### Easy Way
Close all the terminal windows that opened

### Manual Way
Press `Ctrl+C` in each terminal window in reverse order:
1. Producer
2. Dashboard Server
3. Kafka Server
4. Zookeeper

---

## 📊 What You'll See

The live dashboard shows:
- **Real-time log processing** from mixed BGL+HDFS dataset
- **Three detectors**: Static, Adaptive, and ML-based
- **Dynamic detector switching** based on log patterns
- **Anomaly detection results** with confidence scores
- **Live metrics**: logs/second, templates, drift detection

---

## ⚠️ Troubleshooting

**Dashboard shows "Waiting for logs..."**
- Check that Kafka is fully started (look for "INFO [KafkaServer id=0] started" in Terminal 2)
- Restart the producer if it failed to connect

**"NoBrokersAvailable" error**
- Kafka isn't running yet
- Wait longer for Kafka to fully start (it can take 20-30 seconds)

**Port already in use**
- Make sure previous instances are closed
- Restart your computer if services are stuck

---

## 📁 Key Files

- `start_system.ps1` - Automated startup script
- `dashboard_server.py` - WebSocket server for dashboard
- `kafka_pipeline/producer.py` - Streams logs to Kafka
- `config.py` - System configuration
- `training/lstm_autoencoder.keras` - Trained ML model
