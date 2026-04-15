# Chapter 2: Literature Review

This chapter presents a comprehensive review of the existing research on anomaly detection in cloud computing environments. The literature survey examines the theoretical foundations, methodological approaches, datasets, and practical implementations that have shaped the current state of the art. Rather than reviewing each paper in isolation, the chapter is organized thematically—grouping related ideas, techniques, and challenges across studies—to synthesize a coherent understanding of the field and identify the gaps that the proposed hybrid anomaly detection system aims to address.

---

## 2.1 Introduction to the Literature Survey

The rapid growth of cloud computing has created unprecedented challenges in maintaining system reliability, performance, and security. Cloud environments are characterized by massive scale, dynamic workloads, and heterogeneous components that generate enormous volumes of operational data. Anomaly detection—the process of identifying patterns that deviate significantly from expected behavior—has emerged as a cornerstone capability for cloud operations, enabling early identification of failures, performance degradations, security breaches, and SLA violations.

Research in cloud anomaly detection spans multiple disciplines, including computer science, statistics, data mining, and operations research. Over the past decade, approaches have evolved from manual rule-based inspection and basic statistical thresholds to sophisticated machine learning and deep learning techniques. Despite these advances, significant challenges persist in areas such as scalability to high-dimensional data, adaptability to evolving system behavior, cross-system generalization, and the integration of multiple detection paradigms into cohesive, production-ready systems.

This literature review surveys key contributions that inform the design and development of the proposed hybrid anomaly detection system. The following themes are explored: (1) datasets and benchmarks for cloud anomaly detection, (2) data collection architectures and preprocessing pipelines, (3) types of anomalies in cloud systems, (4) traditional statistical and machine learning methods, (5) deep learning approaches for temporal anomaly detection, (6) pattern mining techniques, (7) cross-system and transfer learning approaches, (8) transformer-based language model approaches, (9) evaluation frameworks and metrics, and (10) key challenges, research gaps, and open problems. For each theme, the review draws from the following primary studies:

- **Islam et al. (2025)**: *Anomaly Detection in Large-Scale Cloud Systems: An Industry Case and Dataset* — introduces a high-dimensional telemetry dataset from IBM Cloud and demonstrates autoencoder-based anomaly detection models [1].
- **Jahani and Amirkhizi (2024)**: *Anomaly Detection in Cloud Computing Workloads Based on Resource Usage* — proposes Pattern-AD, a novel Apriori-based pattern mining method for detecting anomalies in cloud server resource usage [2].
- **Zhao et al. (2025)**: *FusionLog: Cross-System Log-based Anomaly Detection via Fusion of General and Proprietary Knowledge* — introduces a zero-label cross-system log anomaly detection method that fuses general and proprietary knowledge using semantic routing, meta-learning, and LLM-based collaborative distillation [3].
- **Pospieszny et al. (2025)**: *ADALog: Adaptive Unsupervised Anomaly Detection in Logs with Self-attention Masked Language Model* — proposes an adaptive unsupervised framework using transformer-based masked language modeling on raw unparsed logs with percentile-based adaptive thresholding [4].

---

## 2.2 Datasets and Benchmarks for Cloud Anomaly Detection

A critical prerequisite for advancing anomaly detection research is the availability of high-quality, representative datasets. The effectiveness of any detection method depends heavily on the data used for training and evaluation. However, as Islam et al. (2025) observe, "there is a shortage of large-scale, real-world datasets available for benchmarking anomaly detection methods" [1]. This section reviews the key datasets and benchmarks discussed in the literature, highlighting their characteristics, strengths, and limitations.

### 2.2.1 Existing Benchmark Datasets for Telemetry-Based Detection

Islam et al. (2025) provide a systematic comparison of widely used benchmark datasets for anomaly detection in cloud systems [1]:

**The Numenta Anomaly Benchmark (NAB)** comprises 57 one-dimensional time series collected from diverse sources such as web traffic, power consumption, and sensor readings. Each dataset contains an average of 6,303 rows, with sizes ranging from 1,127 to 22,695 rows. While NAB is recognized for its utility in evaluating real-time anomaly detection algorithms on streaming data, the authors note that it has "technical weaknesses such as missing values and varying data distributions, limiting its practical utility for high-dimensional anomaly detection tasks" [1].

**The Microsoft Cloud Monitoring Dataset** consists of 67 one-dimensional time series derived from production telemetry signals, including metrics such as database query rates, service API latency, and application crash rates. With an average of 3,757 rows per dataset (ranging from 176 to 20,160 rows), the authors conclude that "its small scale and low dimensionality limit its suitability for modeling complex relationships in high-dimensional cloud telemetry environments" [1].

**The Exathlon Dataset** represents a step forward in scale and dimensionality, containing 93 traces from repeated executions of large-scale stream processing jobs on an Apache Spark cluster. Each trace includes 2,283 metrics. However, Islam et al. note that "it focuses on a fixed set of repeated streaming tasks, which may limit its applicability for capturing the complexities and variability of dynamic cloud environments" [1].

### 2.2.2 The IBM Cloud Telemetry Dataset

To address the limitations of existing benchmarks, Islam et al. (2025) introduce a novel large-scale dataset collected from the IBM Cloud Console—the primary web interface and orchestrator for IBM Cloud [1]. The IBM Cloud is a public cloud infrastructure operating across a global network of over 60 data centers, with the Console deployed across seven production data centers. The Console employs a microservices architecture, with each microservice generating millions of daily logs and telemetry records.

The dataset was collected over approximately 4.5 months (January 22, 2024, to June 7, 2024) and is distinguished by its exceptional scale: it comprises **39,365 rows** (each representing a 5-minute aggregation interval) and **117,448 columns** of aggregated response-time telemetry. The columns encode information about datacenter location, host microservice, API endpoint, HTTP request method, HTTP response status code, and aggregate statistical function (minimum, maximum, median, average, count, standard deviation, skewness, and kurtosis). Approximately 91% of cells contain null values due to the sparsity inherent in datasets where most endpoint–datacenter–method combinations are inactive at any given time [1].

### 2.2.3 The Bitbrains VM Workload Dataset

Jahani and Amirkhizi (2024) evaluate their Pattern-AD method using the GWA-T-12 dataset from Bitbrains, "a service provider specializing in managed hosting and business computing for enterprises" [2]. The dataset includes performance benchmarks from 1,750 virtual machines hosted in a distributed data center. Clients of Bitbrains include major financial institutions such as ING (banking), ICS (credit card operations), and Aegon (insurance), with hosted applications focused on financial reporting and debt settlement. The monitored resource metrics include CPU usage, hard disk activity, RAM consumption, and network throughput, recorded as time series data [2].

### 2.2.4 Log-Based Benchmark Datasets

The log-based anomaly detection studies review a different class of benchmark datasets that focus on system event logs rather than numerical telemetry:

**HDFS (Hadoop Distributed File System)** is described by Zhao et al. (2025) as logs that "record operations on the distributed file system, including file access, data replication, and node status" [3]. The dataset comprises 11,175,629 log lines organized into 575,061 log sequences, of which 558,223 are normal and 16,838 are anomalous. Anomalies are identified via handcrafted labeling rules, and logs are sliced into traces according to block IDs [3].

**BGL (BlueGene/L)** is an open dataset from the BlueGene/L supercomputer at Lawrence Livermore National Labs, featuring 131,072 processors and 32,768 GB of memory [3][4]. BGL logs capture hardware status, task scheduling, and the execution of parallel computing tasks. Pospieszny et al. (2025) report that after cleaning, the BGL dataset contained "211,504 logs, 16,099 unique normal logs and 97 anomalies" [4]. The dataset has 4,747,963 log lines and 85,576 log sequences (49,273 normal, 36,303 anomalous) [3].

**Thunderbird and Spirit** are both derived from high-performance computing clusters and are used by Pospieszny et al. (2025). After cleaning, Thunderbird contained "278,960 logs, 35,485 unique normal logs and 1,019 anomalies," while Spirit contained "524,473 logs, 5,622 unique normal logs and 55 anomalies" [4]. These datasets "differ in terms of log volume, granularity, patterns, event frequency, and foremost nature of anomalous events" [4].

**OpenStack** logs "document operations, events, and errors across various cloud platform components" and were "generated on CloudLab—a flexible research infrastructure for cloud computing" [3]. The dataset includes 207,820 log lines and 3,367 log sequences (2,490 normal, 877 anomalous) [3].

### 2.2.5 The Challenge of Ground Truth Labeling

A recurring theme across the literature is the difficulty of establishing ground truth labels for anomaly detection. Islam et al. (2025) describe a multi-source labeling approach, combining data from three distinct sources [1]:

1. **Issue Tracker**: Focused on customer-impacting events such as service disruptions, followed by root cause analysis.
2. **Test Log**: Recorded alerts from failures in synthetic UI test cases or heartbeat signal disruptions, with incidents logged only when failure thresholds were exceeded to minimize false alarms.
3. **Instant Messenger**: Monitoring of IBM Operations team communications, with only incidents confirmed by the team included in the ground truth.

Through this process, the authors identified a total of 25 anomalies: 3 from the Issue Tracker, 11 from the Test Log, and 11 from the Instant Messenger [1]. The authors acknowledge a key construct validity concern: "some abnormal behavior may not affect end-users (e.g., due to high-availability mechanisms), further complicating the identification of true incidents" [1].

Zhao et al. (2025) highlight a related challenge for log-based methods: "obtaining accurate labels is a scarce and complex task" because "anomaly logs are often buried among a large amount of normal logs" [3]. This scarcity of labeled data motivates the development of zero-label and unsupervised approaches.

---

## 2.3 Data Collection Architectures and Preprocessing Pipelines

The architecture for collecting, processing, and transforming raw system data into features suitable for anomaly detection is a critical but often underappreciated aspect of cloud monitoring systems. The reviewed literature provides insights into several distinct approaches to this challenge.

### 2.3.1 Publish/Subscribe Architecture with Redis

Islam et al. (2025) describe a sophisticated data pipeline built around a Publish/Subscribe (Pub/Sub) mechanism using Redis for managing the high-volume telemetry data generated by the IBM Cloud Console's microservices [1]. The microservices publish their logs through a Redis Pub/Sub system, and a sub-pipeline called "Firehose" subscribes to this stream, continuously receiving log data in Zipkin format (later upgraded to OpenTelemetry format). Containerized microservices, managed by Kubernetes, connect to Firehose to perform Extract, Transform, and Load (ETL) operations, storing the processed data in IBM Cloud Object Store (COS) [1].

### 2.3.2 Temporal Aggregation: The 5-Minute Window

A key preprocessing decision described by Islam et al. (2025) is the aggregation of telemetry data into 5-minute intervals aligned with astronomical time. The choice of a 5-minute window was "based on feedback from the IBM Ops team to reduce noise and improve data usability" [1]. Within each interval, eight aggregation functions are applied to the response time data: minimum, maximum, median, average, count, standard deviation, skewness, and kurtosis. This temporal aggregation reduces data volume, smooths out high-frequency noise, and creates consistent-length feature representations suitable for neural network input [1].

### 2.3.3 Feature Extraction Through Discretization

Jahani and Amirkhizi (2024) take a fundamentally different approach to preprocessing through discretization—transforming continuous resource usage metrics into discrete symbolic representations [2]. Their feature extraction process involves three sub-steps:

1. **Removing Redundant Features**: Columns where no changes have occurred are identified and removed.
2. **Handling Non-Standard Values**: Columns containing non-standard values (e.g., "infinity") are identified. If the frequency of such values is less than 10%, only the affected rows are removed; if it exceeds 10%, the entire column is deleted.
3. **Discretization**: The remaining features are transformed into discrete bins. For features with five or fewer unique values, each unique value is assigned a symbolic label. For features with more than five unique values, equal-width binning is applied (e.g., CPU usage 1–20% → CPU1, 20–40% → CPU2, etc.) [2].

### 2.3.4 Log Parsing Versus Parser-Free Approaches

A significant methodological divide in the literature concerns whether system logs should be parsed into structured event templates before analysis, or processed in their raw form.

**Parsing-based approaches** are used by Zhao et al. (2025), who employ the classic log parsing technique Drain to "process unstructured raw logs from various systems and extract log events" [3]. Events are then encoded into semantic embedding vectors for downstream analysis. This approach benefits from structured representations but, as Pospieszny et al. (2025) note, parsing-based strategies are "prone to losing a significant amount of information in case of changes in log structure, resulting in brittle pipelines that fail to handle new or evolving formats" [4].

**Parser-free approaches** are advocated by Pospieszny et al. (2025), who propose a "lightweight cleaning procedure that avoids parsing" [4]. Instead of extracting structured templates, ADALog applies minimal transformations: removing timestamps, splitting compound tokens, replacing file paths with a generic `filepath` token, and substituting numerical values and addresses with placeholder tokens (`float`, `address`). This "targeted, transformation-based approach minimizes extraneous information and potential bias, yielding a noise-reduced representation that enhances the robustness of the subsequent anomaly detection process" [4].

This divide reflects a fundamental trade-off between the information-rich but fragile nature of parsed representations and the robuster but potentially noisier approach of working with raw logs.

---

## 2.4 Taxonomy of Anomaly Types in Cloud Systems

Understanding the different types of anomalies that can occur in cloud systems is essential for designing effective detection methods. The literature identifies several categories of anomalies, each requiring different analytical approaches.

### 2.4.1 Point Anomalies

Jahani and Amirkhizi (2024) define point anomalies as "random and unpredictable irregularities" where a single data point falls outside the expected range defined by the model [2]. In cloud environments, examples include sudden spikes in CPU usage, unexpected peaks in network throughput, or individual error rate readings that are several standard deviations above the historical norm.

Islam et al. (2025) provide concrete evidence of point anomalies in their IBM Cloud dataset, demonstrating that the distribution of 5XX error counts exhibits a "right-skewed distribution, with a few timestamps exhibiting very high counts" [1].

### 2.4.2 Contextual Anomalies

Jahani and Amirkhizi (2024) describe contextual anomalies where "patterns are derived from time series data, and any new observations falling outside of these patterns are deemed abnormal" [2]. A data point that is normal in one context may be anomalous in another—for instance, high CPU usage during peak hours is normal but the same level at 3:00 AM could indicate a problem.

Pospieszny et al. (2025) reveal contextual anomalies at the token level within individual logs. Their heatmap analysis shows that "normal logs exhibit higher prediction probabilities concentrated in contiguous regions, particularly in the middle-to-late token positions," while "anomalous logs display fragmented and irregular patterns, characterized by scattered low-probability regions" [4]. This demonstrates that contextual deviations can manifest not only at the time series level but also at the internal structure level of individual log entries.

### 2.4.3 Collective Anomalies

Jahani and Amirkhizi (2024) define collective anomalies as "a set of observations that collectively deviate from the overall pattern of observations. Individually, these observations may be classified as normal or abnormal states. However, they are considered abnormal only when they manifest collectively" [2]. Examples include gradual memory leaks or coordinated attack sequences.

### 2.4.4 Cross-System Anomaly Patterns

Zhao et al. (2025) introduce a novel categorization relevant to multi-system environments, distinguishing between **general logs** and **proprietary logs** [3]. General logs "comprise entries that exhibit consistent semantic or structural characteristics across multiple systems, thereby reflecting shared operational patterns." Proprietary logs "consist of entries unique to a particular system, characterized by distinct semantics or formats that capture its specific behaviors" [3]. For example, a timeout event may appear across different systems (general), while a DataNode block-file offset change is unique to HDFS (proprietary). This categorization has important implications for understanding how anomaly patterns transfer across systems.

### 2.4.5 The Challenge of Anomaly Discrimination

Islam et al. (2025) raise an important practical distinction between types of anomalies based on their operational impact. Their analysis reveals that some anomalies detected by the models are "genuine deviations from normal behavior" but do not correspond to any recorded issues because they were "mitigated by measures such as redirecting traffic to healthy instances as a high availability strategy" [1]. The authors frame the distinction between customer-impacting anomalies and automatically resolved ones as "an open challenge" [1].

---

## 2.5 Statistical and Traditional Machine Learning Methods

The literature surveys several established statistical and machine learning methods for anomaly detection, evaluating their applicability to cloud workload data.

### 2.5.1 Distance-Based Methods: K-Nearest Neighbors (KNN)

Jahani and Amirkhizi (2024) evaluate KNN as a baseline method, describing it as "a supervised learning approach utilized for classifying multi-class or two-class data" that is "non-parametric, meaning it does not make assumptions about the underlying data distribution" [2]. In their experimental evaluation using the Bitbrains dataset, KNN achieved a recall of 0.697 and accuracy of 0.506, with 621 true positives and 569 false positives [2]. The authors attribute the modest performance to KNN's difficulty in handling cases where "data points are not close to each other, but still need to be in a group" [2].

### 2.5.2 Clustering-Based Methods: K-Means

K-Means was evaluated by Jahani and Amirkhizi (2024), achieving accuracy of 0.581 and precision of 0.878. The authors note that K-Means, "like the SVM method, is suitable for data that can be linearly separated, while in the selected data set, because all cases of attacks are classified as abnormal and other cases as normal, linear separation is almost impossible" [2].

### 2.5.3 Tree-Based Methods: Isolation Forest

The Isolation Forest method performed poorest among the baselines in Jahani and Amirkhizi's evaluation, achieving only 0.460 accuracy with zero precision [2]. The authors explain that this method "starts by building smaller models of random forest and then examines new events by comparing the features of that event with random forests," and the resulting pattern similarity "often causes the new event to be very similar to one of the patterns in the random forest and reduces its accuracy" [2].

### 2.5.4 Statistical Methods: S-ESD and SH-ESD

Jahani and Amirkhizi (2024) discuss two important statistical methods. **Seasonal ESD (S-ESD)** utilizes time series decomposition to isolate seasonal components and applies the Extreme Studentized Deviate test on residuals to identify anomalies. However, "S-ESD may not be effective for datasets with a high proportion of anomalies" [2]. **Seasonal Hybrid ESD (SH-ESD)**, developed at Twitter, addresses this by being designed specifically for "time series datasets characterized by a relatively high proportion of anomalies" [2].

---

## 2.6 Deep Learning Approaches for Temporal Anomaly Detection

Deep learning methods represent the most sophisticated approaches to anomaly detection in cloud systems, offering the ability to capture complex non-linear dependencies and temporal patterns in high-dimensional data.

### 2.6.1 ANN-Based Autoencoder

Islam et al. (2025) implement an ANN (Artificial Neural Network) Autoencoder based on Multi-Layer Perceptrons [1]. The architecture consists of an input layer of 2,410 dimensions (derived from selecting only 5XX HTTP error code features with the "count" aggregate function, plus four seasonality features using sine and cosine trigonometric functions). A series of dense layers progressively compress the data through layers of 128 and 64 neurons, each followed by Leaky ReLU activations, batch normalization, and dropout, down to a latent space of 14 neurons. The decoder mirrors the encoder. The model has approximately 6.4 × 10⁵ trainable parameters [1].

The autoencoder operates on a semi-supervised principle: trained exclusively on normal data (five weeks from January 26 to February 29, 2024), it learns to compress and reconstruct normal patterns. When presented with anomalous data, the reconstruction error increases, signaling potential anomalies [1].

### 2.6.2 GRU-Based Autoencoder

The second model presented by Islam et al. (2025) is a GRU (Gated Recurrent Unit) Autoencoder designed to capture temporal dependencies [1]. The architecture features seven stacked GRU layers compressing the 2,410-feature input into a latent space of 14 features, with each GRU layer using 16 units with ReLU activation. The model has approximately 1.8 × 10⁷ trainable parameters—roughly 28 times more than the ANN autoencoder [1]. The GRU architecture was chosen for its efficiency in modeling sequential data, and in prior work "could detect anomalies up to 20 minutes earlier than previous monitoring systems and significantly reduced false alerts" [1].

### 2.6.3 Anomaly Likelihood Function

Rather than using a simple threshold on reconstruction error, Islam et al. (2025) employ an anomaly likelihood function that adds statistical rigor [1]. The function maintains a rolling window of the last *W* error values modeled as a normal distribution. At each time step, the empirical mean and standard deviation are computed over the long-term window *W*, and a short-term mean is computed over a smaller window *W′*. The anomaly likelihood is then computed using the Gaussian tail probability. Parameters (*Lₜ* = 0.9996, *W* = 30, *W′* = 2) were selected through grid search [1].

### 2.6.4 LSTM and RNN-Based Methods

Zhao et al. (2025) survey several influential deep learning methods in the log domain. **DeepLog** "employs LSTM networks to model normal log template index sequences and identifies anomalies when new logs deviate from these learned patterns" [3]. However, Pospieszny et al. (2025) note that "DeepLog's restriction to sequential modelling and log parsing hinders its applicability in distributed systems with asynchronous logs or unordered sequences" [4]. **LogAnomaly** "extends unsupervised detection by capturing sequential and quantitative anomalies from semantic log embeddings" but "is constrained to parsing-based preprocessing and is therefore not as versatile to different log formats" [4].

### 2.6.5 Experimental Results from Autoencoder Models

Islam et al. (2025) report the following performance on the IBM Cloud dataset [1]:

| Model | TP | TN | FP | FN | NAB (Standard) | NAB (Low FN) |
|-------|----|----|----|----|-----------------|---------------|
| GRU AE | 8 | 25,450 | 71 | 959 | 6.06 | 14.57 |
| ANN AE | 8 | 25,445 | 76 | 959 | 4.61 | 13.60 |

Both models detected only 6 out of 19 anomalies in the test period, with low NAB scores. Neither detected any of the 7 Test Log anomalies. The authors interpret these results candidly: "A test of commonly used anomaly detection models shows low performance, with only 6 anomalies detected out of 19" [1], framing this as a call "to develop more sophisticated models to address this issue" [1].

---

## 2.7 Pattern Mining Approaches for Anomaly Detection

Pattern mining offers an alternative paradigm to statistical and neural network-based methods by framing anomaly detection as a problem of discovering and matching discrete patterns in the data.

### 2.7.1 The Pattern-AD Algorithm

The Pattern-AD algorithm proposed by Jahani and Amirkhizi (2024) is structured in three phases [2]:

**Phase 1: Data Preprocessing** — Feature extraction (removing redundant and non-standard features) and discretization (converting continuous values to discrete bins).

**Phase 2: Model Construction** — Uses the Apriori data mining algorithm to discover frequent patterns in the discretized training data, with a minimum support value of 2. Patterns are filtered for **valid patterns** containing at least one label indicating normal (A0) or abnormal (A1) state, then divided into normal and abnormal pattern sets [2].

**Phase 3: Model Testing** — Each test sample is discretized and compared against the mined patterns for classification [2].

### 2.7.2 Performance Results

| Algorithm | Recall | Accuracy | Precision | F-Measure |
|-----------|--------|----------|-----------|-----------|
| Pattern-AD | 1.000 | 0.99976 | 0.99953 | 0.99976 |
| KNN | 0.697 | 0.506 | 0.522 | 0.596 |
| K-Means | 0.341 | 0.581 | 0.878 | 0.450 |
| Isolation Forest | 0.460 | 0.460 | 0.000 | 0.000 |

Pattern-AD achieved near-perfect performance, with 851 true positives and 816 true negatives, zero false positives and zero false negatives, significantly outperforming the baseline methods [2].

### 2.7.3 Robustness to Missing Values

A distinctive feature of Pattern-AD is its robustness to missing values, maintaining high accuracy (0.987) even with null values in test data. The method is "completely independent of the length of the pattern and can be trained and used even with the null value in the data set" [2]. However, the authors caution that "if a large amount of the data set has null value, the proposed method will have problems in accuracy" [2].

### 2.7.4 Limitations: Execution Time

Pattern-AD's primary limitation is execution time—approximately 3 minutes for 1,668 test samples, translating to about 1.5 seconds per individual event. The authors acknowledge this as "the only drawback of this method" [2], highlighting the accuracy–efficiency trade-off central to anomaly detection system design.

---

## 2.8 Cross-System and Transfer Learning Approaches

A major challenge in anomaly detection is the deployment of models across different systems, where labeled data may be scarce or unavailable. This section examines approaches that address cross-system generalization.

### 2.8.1 The Cross-System Challenge

Zhao et al. (2025) identify the fundamental problem: "Different systems are typically maintained by different developers, so logs often exhibit inconsistencies in naming, format, and terminology. Even when logs are semantically equivalent, their expressions may differ markedly across systems" [3]. Furthermore, "each system implements unique functionality, it produces system-specific log entries that are absent in other systems" [3].

Existing cross-system methods rely on either **transfer learning** or **meta-learning**. Transfer learning methods like LogTransfer and LogTAD "share only part of the neural network structure between source and target systems, and can achieve good performance only under specific conditions" [3]. Meta-learning methods like MetaLog "introduces a meta-learning method that enhances generalization across systems via globally consistent semantic embeddings and meta-learning techniques" [3] but is "constrained by the scarcity of labeled logs" [3].

### 2.8.2 The FusionLog Framework

To overcome the limitations of existing cross-system approaches, Zhao et al. (2025) propose **FusionLog**, "a novel zero-label cross-system log-based anomaly detection method that effectively achieves the fusion of general and proprietary knowledge, enabling cross-system generalization without any labeled target logs" [3]. The framework comprises three core components:

**Training-free Semantic Routing**: A cosine-similarity-based router dynamically partitions unlabeled target logs into "general logs" and "proprietary logs" based on their semantic similarity to the source system's event embeddings. The sequence-level similarity is computed by taking the minimum event-level similarity (the "bottleneck event"), and a threshold τ determines the partition [3].

**Small Model Based on System-Agnostic Representation Meta-Learning**: For general logs, FusionLog employs a small model consisting of a GRU-based feature extractor with an attention mask layer, an anomaly classifier, and a domain classifier. The model is trained using adversarial unsupervised domain adaptation combined with meta-learning to extract system-agnostic general knowledge [3].

**Multi-Round Collaborative Knowledge Distillation and Fusion**: For proprietary logs, FusionLog employs an iterative process combining a Large Language Model (Qwen3) with the small model. The LLM generates pseudo-labels through retrieval-augmented generation (RAG), and a data selection module filters "clean" and "noisy" samples based on label agreement between LLM and small model predictions, with a dynamic confidence threshold that "significantly enhances the efficiency of knowledge distillation by preventing training stagnation" [3].

### 2.8.3 FusionLog Performance

Under fully zero-label conditions, FusionLog achieves F1-scores exceeding 90% across all four cross-system transfer settings [3]:

| Setting | Precision | Recall | F1-Score |
|---------|-----------|--------|----------|
| HDFS → BGL | 97.52 | 95.21 | 94.29 |
| BGL → HDFS | 99.20 | 79.09 | 90.11 |
| OpenStack → HDFS | 99.20 | 93.75 | 90.11 |
| OpenStack → BGL | 82.54 | 94.65 | 90.11 |

These results significantly outperform state-of-the-art cross-system methods. Notably, without proprietary knowledge injection, the small model performed poorly on proprietary logs (F1-score = 54), but after injection, performance increased dramatically to F1-score = 89 [3]. This demonstrates the critical importance of addressing the general–proprietary knowledge gap.

### 2.8.4 The Zero-Label Cold Start Problem

Zhao et al. (2025) emphasize that the zero-label scenario represents "an extremely challenging scenario in cross-system log-based anomaly detection" [3]. Unlike few-label settings where "a small set of labeled samples can guide adaptation to domain shifts, zero-label generalization must rely solely on labeled data from the source system and unlabeled data from the target system" [3]. FusionLog's ability to achieve strong performance without any target labels represents a significant advance, as it "greatly reduces annotation costs" [3] and enables deployment to new systems without requiring an initial labeling phase.

---

## 2.9 Transformer-Based Language Model Approaches

The application of transformer-based language models to log anomaly detection represents a paradigm shift from traditional sequence-based and parsing-dependent methods.

### 2.9.1 The ADALog Framework

Pospieszny et al. (2025) propose **ADALog**, "an adaptive, unsupervised anomaly detection framework designed for practical applicability across diverse real-world environments" [4]. Unlike traditional methods, ADALog "operates on individual unstructured logs, extracts intra-log contextual relationships, and performs adaptive thresholding on normal data" [4], eliminating the need for log parsing, strict sequence dependencies, or labeled data.

The framework is built upon the **DistilBERT** architecture, "a streamlined variant of BERT, designed to capture intricate contextual relationships while reducing computational overhead" [4]. The approach operates in three phases:

**Phase 1: Fine-Tuning on Normal Data** — DistilBERT is fine-tuned on normal log entries using a Masked Language Modeling (MLM) objective, where 15% of tokens are randomly masked and the model is trained to predict them. The training minimizes the cross-entropy loss over masked tokens, producing "domain-adapted weights that accurately model the statistical distribution, syntax, and semantics of normal log entries" [4].

**Phase 2: Prediction and Threshold Selection** — The fine-tuned model is applied to a separate validation set of normal logs to compute token-level prediction probabilities, which are aggregated into log-level anomaly scores. The adaptive threshold is set at the 90th percentile of the normal log anomaly score distribution, ensuring "that only the top 10% of normal logs (those with the highest anomaly scores) are near the decision boundary, reducing misclassification of normal logs as anomalies while still capturing true anomalous deviations" [4].

**Phase 3: Anomaly Detection** — During inference, each log entry's anomaly score is compared against the threshold, with entries exceeding it classified as anomalous [4].

### 2.9.2 ADALog Performance

ADALog demonstrates strong and consistent performance across three diverse benchmark datasets [4]:

| Dataset | Precision | Recall | F1-Score |
|---------|-----------|--------|----------|
| BGL | 0.91 | 0.93 | 0.92 |
| Thunderbird | 0.90 | 1.00 | 0.94 |
| Spirit | 0.92 | 0.98 | 0.95 |

These results are particularly notable as ADALog achieves them in a fully unsupervised manner without any labeled anomaly data, sequence dependencies, or log parsing. On Thunderbird, ADALog achieves perfect recall (1.00), meaning it detects every anomalous event [4].

### 2.9.3 The Importance of Domain-Specific Fine-Tuning

A critical finding from Pospieszny et al. (2025) is that "without domain-specific fine-tuning, the model's outputs were nearly random, as it failed to capture the subtle syntactic and semantic patterns inherent in system logs" [4]. General text pretraining "does not suffice for the unique demands of log analysis since system logs often contain specialized tokens, hardware or software specific message formats, and recurring patterns of normal behavior that are absent in typical pretraining corpora" [4]. By fine-tuning on normal log data, the model learns log-specific regularities, reducing false positives and significantly enhancing recall.

### 2.9.4 Token Position Analysis and Explainability

ADALog provides a unique contribution through its token-level explainability analysis. Heatmap visualizations reveal that "anomalies are often associated with localized disruptions in token prediction probabilities within individual logs, particularly in the middle-to-late token positions where contextual dependencies are strongest" [4]. Specifically:
- BGL logs have "well-organized system events and rather homogeneous prefixes," making initial tokens highly predictable even in anomalous cases, while anomalies appear as deviations in central and latter tokens containing system parameters and error messages [4].
- Thunderbird logs show "reduced confidence in prediction dramatically after the 20–30th token positions, which correspond to volatile fields like pointers and variables" [4].
- Spirit logs exhibit "high prediction probabilities for static metadata at the beginning, with anomalies occurring in areas that contain dynamic variables such as file paths and session identifiers" [4].

### 2.9.5 Other Transformer-Based Methods

Zhao et al. (2025) survey several related transformer-based approaches. **LogBERT** "utilizes BERT and a masked language modeling task to detect anomalies within sequences" but has been "criticized for data leakage during evaluation" [4]. **LogELECTRA** "introduces an adversarial token replacement objective" but is "dependent on log parsing like Drain, which introduces risk of information loss" [4]. **LogRobust** "uses TF-IDF and word embeddings to encode logs as semantic vectors" integrated into an attention-based Bi-LSTM model [3]. **RAGLog** "leverages a Retrieval-Augmented LLM integrated with a vector database in a QA-style pipeline" [3], but its performance is "highly sensitive to prompt design and the quality of retrieved positive examples" [3].

---

## 2.10 Evaluation Frameworks and Metrics

The choice of evaluation metrics significantly influences the assessment of anomaly detection methods. The literature reveals important considerations about how detection performance should be measured.

### 2.10.1 Confusion Matrix Metrics

All four reviewed studies employ the standard confusion matrix framework with derived metrics including Precision, Recall/Sensitivity, Accuracy, and F-Measure/F1-Score [1][2][3][4]. Zhao et al. (2025) formally define these as: Precision = TP/(TP+FP), Recall = TP/(TP+FN), and F1 = 2·Precision·Recall/(Precision+Recall) [3].

### 2.10.2 The Numenta Anomaly Benchmark (NAB) Score

Islam et al. (2025) employ the NAB score for time series anomaly detection, which "rewards early detection (TP) within an anomaly window and penalizes false positives and false negatives" [1]. Key features include window-based evaluation, early detection rewards, and configurable cost profiles—"Standard" (balanced) and "Reward Low FN" (harsher false negative penalty) [1].

### 2.10.3 Adaptive Thresholding as Evaluation Strategy

Pospieszny et al. (2025) introduce a notable evaluation approach by using the anomaly score distribution itself to determine the classification threshold. Their 90th percentile adaptive thresholding ensures the threshold "is determined entirely by normal behavior" [4], avoiding the need for labeled anomaly data during threshold calibration and providing a "robust unsupervised separation of normal and anomalous logs, that adjusts to evolving log behaviors and diverse system architectures" [4].

---

## 2.11 Key Challenges and Open Problems

The reviewed literature identifies several persistent challenges in cloud anomaly detection that motivate the proposed hybrid approach.

### 2.11.1 High Dimensionality

Islam et al. (2025) identify high dimensionality as a primary challenge: "many existing methods struggle to maintain accuracy in the presence of this 'curse of dimensionality,' which hampers both performance and precision" [1]. Their IBM Cloud dataset, with approximately 1.1 × 10⁵ features, exemplifies this challenge. High-dimensional data "requires more input for generalization and results in data sparsity, where data points become scattered and isolated" [1].

### 2.11.2 Non-Stationarity and Concept Drift

Cloud systems are "inherently non-stationary: the hardware and software stacks are constantly evolving, new features are regularly introduced, and the number of active users and their workloads fluctuate over time" [1]. Pospieszny et al. (2025) note that ADALog addresses this through adaptive thresholding, where "the model dynamically adapts to evolving system behaviors, contributing to generalization while eliminating the rigidity of heuristic-based thresholds" [4]. Jahani and Amirkhizi (2024) contrast static methods that "don't incorporate temporal changes" with adaptive methods that "delve deeper into changes within datasets, comprehensively learning dynamic events" [2].

### 2.11.3 The Label Scarcity Problem

Label scarcity emerges as perhaps the most pervasive challenge. Zhao et al. (2025) state that "in real-world web systems, due to the fact that anomaly logs are often buried among a large amount of normal logs, obtaining accurate labels is a scarce and complex task" [3]. This motivates the development of unsupervised methods like ADALog [4], semi-supervised approaches like autoencoders trained on normal data [1], and zero-label cross-system methods like FusionLog [3].

### 2.11.4 Cross-System Generalization

The challenge of deploying anomaly detection models across different systems is highlighted by Zhao et al. (2025), who identify "the pronounced disparity in proprietary knowledge across different systems, coupled with the mismatch between general and proprietary knowledge" as "a significant barrier to effective cross-system log-based anomaly detection" [3]. Existing transfer learning methods "guarantee performance only under specific assumptions and may face substantial difficulties when the distribution discrepancy is significant" [3].

### 2.11.5 Scalability and Computational Cost

The trade-off between detection accuracy and computational cost is a recurring theme. Islam et al. (2025) report that "hyperparameter tuning for the trained models demanded significant computational resources, often resulting in prolonged training times and system bottlenecks" [1]. Jahani and Amirkhizi's Pattern-AD requires 3 minutes for 1,668 test samples [2]. FusionLog requires approximately 22 minutes for training due to multi-round learning [3]. Pospieszny et al. (2025) acknowledge that transformer-based approaches "may not be readily applicable for real-time anomaly detection in low-latency environments" [4], suggesting future work on "knowledge distillation and knowledge transfer" through a "hybrid architecture where a large unsupervised model operates in the cloud to continuously process unseen log data" while periodically transferring knowledge to "a smaller, lightweight supervised model designed to run on edge devices" [4].

### 2.11.6 The Parsing Dependency Problem

Pospieszny et al. (2025) highlight that "majority of the research and applications in the ML-driven log anomaly detection domain depend on parsers that rely on predefined structures leading to potential loss of critical rare information" [4]. Log parsing tools "often fail when confronted with diverse or evolving patterns" [4]. This observation is supported by Zhao et al. (2025), who note that even within the log parsing approach, different systems' log entries may have fundamentally different structures, making a universal parser difficult to design.

### 2.11.7 Sequence Dependency Limitations

Many existing methods assume that logs arrive in well-ordered sequences, an assumption that Pospieszny et al. (2025) challenge: logs "can be either normally sequential or partially or completely unstructured sequences and some systems are able to produce numerical summaries thus compromising the temporal trace continuity" [4]. ADALog addresses this by operating on individual log entries rather than sequences, achieving "adaptability to diverse logging formats" [4].

---

## 2.12 Comparative Analysis

This section provides a comparative analysis of the four reviewed studies, highlighting their methodological approaches, key strengths, and limitations.

### 2.12.1 Methodological Comparison

| Aspect | Islam et al. (2025) | Jahani & Amirkhizi (2024) | Zhao et al. (2025) | Pospieszny et al. (2025) |
|--------|---------------------|---------------------------|---------------------|--------------------------|
| **Data Type** | Numerical telemetry | Resource usage metrics | System event logs | System event logs |
| **Approach** | ANN/GRU Autoencoders | Apriori pattern mining | Meta-learning + LLM | Transformer MLM |
| **Supervision** | Semi-supervised | Supervised | Zero-label | Unsupervised |
| **Preprocessing** | 5-min window aggregation | Discretization + binning | Drain log parsing | Lightweight cleaning |
| **Key Innovation** | Large-scale IBM Cloud dataset | Pattern-based null-tolerant detection | General/proprietary knowledge fusion | Parser-free adaptive thresholding |
| **Dataset Scale** | 39,365 × 117,448 | 1,750 VMs | 11M+ log lines | 211K–524K logs |
| **Best F1-Score** | 6.06 (NAB) | 0.99976 | >0.90 | 0.92–0.95 |

### 2.12.2 Strengths and Limitations Summary

| Study | Key Strengths | Key Limitations |
|-------|---------------|-----------------|
| Islam et al. (2025) | Real-world production dataset; honest evaluation on large-scale data; multi-source ground truth | Low detection rate (6/19 anomalies); high computational cost; requires domain expertise for feature selection |
| Jahani & Amirkhizi (2024) | Near-perfect accuracy; robust to missing values; interpretable pattern-based approach | High execution time; evaluated on smaller dataset; discretization may lose information |
| Zhao et al. (2025) | Works without any target labels; fuses general and proprietary knowledge; leverages LLM capabilities | Requires LLM during training; moderate training time increase; performance depends on routing threshold |
| Pospieszny et al. (2025) | No parsing or sequence dependencies; fully unsupervised; strong explainability via token analysis | Higher computational cost for transformers; primarily offline batch processing; may struggle with real-time requirements |

---

## 2.13 Research Gaps and Theoretical Foundations

The comprehensive review of existing literature reveals several critical research gaps that the proposed hybrid anomaly detection system aims to address.

### 2.13.1 Identified Research Gaps

1. **Lack of Dynamic Method Selection**: Existing systems typically employ a single detection method uniformly. Islam et al.'s results demonstrate that autoencoders alone detect only 6 out of 19 anomalies on real-world data [1], while Jahani and Amirkhizi's Pattern-AD achieves near-perfect accuracy at significant computational cost [2]. No existing system dynamically selects the most appropriate detection method based on current data characteristics—a capability that the proposed dynamic decision engine addresses.

2. **The Efficiency–Accuracy Dilemma Without Resolution**: The trade-off between accuracy and computational cost is well-documented across all four studies but remains unresolved. Lightweight methods are fast but miss anomalies; sophisticated methods are accurate but computationally expensive. The proposed system's tiered approach (static → adaptive → ML) provides a principled resolution by escalating computational complexity only when simpler methods prove insufficient.

3. **Limited Integration of Multiple Detection Paradigms**: While Islam et al. (2025) categorize detection into supervised, unsupervised, and semi-supervised paradigms [1], and Jahani and Amirkhizi (2024) contrast static and dynamic methods [2], no existing system integrates multiple paradigms under a single orchestrating engine. The proposed system's combination of static threshold detectors, adaptive rolling-window detectors, and machine learning models fills this gap.

4. **Insufficient Attention to Practical Deployment**: Pospieszny et al. (2025) note that transformer-based models "may not be readily applicable for real-time anomaly detection in low-latency environments" [4], and suggest a cloud-edge hybrid architecture as future work. The proposed system's design directly addresses deployment concerns by balancing detection sophistication with operational efficiency.

5. **The Gap Between Benchmark and Production Performance**: Islam et al.'s candid evaluation showing only 6/19 anomaly detection on real-world IBM Cloud data [1] highlights the significant gap between benchmark results and production deployment, motivating the need for more robust and adaptive systems.

### 2.13.2 Theoretical Foundations for the Proposed System

The proposed hybrid anomaly detection system draws from several theoretical foundations identified in the literature:

- **Semi-supervised learning theory** (Islam et al., 2025): Training exclusively on normal data to identify deviations, as demonstrated by the autoencoder approach [1].
- **Pattern mining theory** (Jahani and Amirkhizi, 2024): Using frequent pattern discovery to establish baseline behavior models that are robust to incomplete data [2].
- **Knowledge fusion and transfer** (Zhao et al., 2025): The principle that both general (shared) and proprietary (system-specific) knowledge must be captured for effective detection across evolving environments [3].
- **Adaptive thresholding** (Pospieszny et al., 2025): Dynamic calibration of detection boundaries based on normal behavior distributions rather than fixed heuristics [4].
- **Multi-paradigm integration**: The insight from all four studies that no single approach excels across all anomaly types and operational conditions, necessitating a hybrid system that intelligently selects methods.

---

## 2.14 Summary

This chapter has presented a comprehensive thematic review of four key research contributions that form the literature foundation for this dissertation. The review has covered ten major themes—datasets and benchmarks, data collection architectures, anomaly taxonomy, statistical and ML methods, deep learning approaches, pattern mining techniques, cross-system transfer learning, transformer-based language model approaches, evaluation frameworks, and challenges—synthesizing evidence from all four studies to construct a coherent picture of the current state of cloud anomaly detection research.

Key findings from the reviewed literature include:

1. **The gap between benchmark and production performance**: While deep learning methods show promise on smaller benchmarks, Islam et al.'s results on real-world IBM Cloud data (6/19 anomalies detected) reveal significant room for improvement, while Zhao et al. demonstrate that cross-system transfer remains challenging without addressing the general–proprietary knowledge divide [1][3].

2. **The accuracy–efficiency dilemma**: Pattern-AD achieves near-perfect accuracy but at significant computational cost [2], autoencoders offer faster inference but lower detection rates [1], transformer-based methods provide strong generalization but require substantial computational resources [4]. This trade-off motivates the dynamic, tiered approach proposed in this dissertation.

3. **The importance of multi-paradigm integration**: No single method excels across all anomaly types and operational conditions. The three-paradigm classification (supervised, unsupervised, semi-supervised) [1], the anomaly taxonomy (point, contextual, collective) [2], the general–proprietary knowledge distinction [3], and the parsing versus parser-free debate [4] all point to the need for systems that can intelligently combine multiple approaches.

4. **The evolution toward unsupervised and zero-label methods**: The literature shows a clear trend toward methods that reduce dependence on labeled data—from semi-supervised autoencoders [1] to fully unsupervised transformer-based detection [4] to zero-label cross-system transfer [3]—reflecting the practical reality that labeled anomaly data is scarce in production environments.

5. **The need for adaptability and explainability**: Modern cloud systems are non-stationary and heterogeneous, requiring detection methods that adapt to changing conditions [1][4] while providing interpretable outputs that help operators understand and act on detected anomalies [4].

These findings directly inform the design of the proposed hybrid anomaly detection system, which integrates static, adaptive, and machine learning detection methods under a dynamic decision engine that selects the most appropriate method based on current data characteristics—addressing the key research gaps identified in this review.

---

## References

[1] M. S. Islam, M. S. Rakha, W. Pourmajidi, J. Sivaloganathan, J. Steinbacher, and A. Miranskyy, "Anomaly Detection in Large-Scale Cloud Systems: An Industry Case and Dataset," Dept. of Computer Science, Toronto Metropolitan University and IBM Canada Lab, January 2025. Available: https://doi.org/10.5281/zenodo.14062900

[2] A. Jahani and P. Jourabchi Amirkhizi, "Anomaly Detection in Cloud Computing Workloads based on Resource Usage," Faculty of Electrical and Computer Engineering, Sahand University of Technology, Tabriz, Iran, July 2024. DOI: https://doi.org/10.21203/rs.3.rs-4585077/v1

[3] X. Zhao, T. Jia, M. He, X. Yang, and Y. Li, "FusionLog: Cross-System Log-based Anomaly Detection via Fusion of General and Proprietary Knowledge," Peking University, Beijing, China, 2025. Available: arXiv:2511.05878v2

[4] P. Pospieszny, W. Mormul, K. Szyndler, and S. Kumar, "ADALog: Adaptive Unsupervised Anomaly Detection in Logs with Self-attention Masked Language Model," NeuroEdge AI, Cognizant, May 2025. Available: arXiv:2505.13496v1

---
