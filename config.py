# Configuration for Cloud Log Anomaly Detection System

# Kafka Configuration
KAFKA_BROKER = "localhost:9092"
KAFKA_TOPIC_RAW_LOGS = "raw-logs"
KAFKA_TOPIC_PARSED_LOGS = "parsed-logs"
KAFKA_CONSUMER_GROUP = "log-anomaly-detector"

# File Paths
HDFS_LOG_FILE = "loghub-master/HDFS/HDFS_2k.log"
BGL_LOG_FILE = "loghub-master/BGL/BGL_2k.log"     # ML model trained on this
LINUX_LOG_FILE = "loghub-master/Linux/Linux_2k.log"  # Very different format
MIXED_LOG_FILE = "loghub-master/mixed_logs.log"  # Combined heterogeneous logs

# Use mixed dataset for dynamic switching demo
ACTIVE_LOG_FILE = MIXED_LOG_FILE

DRAIN3_CONFIG = "drain3.ini"

# Streaming Configuration
PRODUCER_DELAY_MS = 200  # Delay between sending logs (200ms = ~5 logs/sec) - Slower for visual demo
MAX_LOGS_DEFAULT = 1500  # Stream 1500 logs for testing
