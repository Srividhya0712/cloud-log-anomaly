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

# Set margins (1 inch all sides)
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
    # Fix font for East Asian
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
    """parts is list of (text, bold, italic) tuples"""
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
    # Header
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        run = cell.paragraphs[0].add_run(h)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(0, 0, 0)
    # Data
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx+1].cells[c_idx]
            cell.text = ''
            run = cell.paragraphs[0].add_run(str(val))
            run.font.name = 'Times New Roman'
            run.font.size = Pt(11)
            run.font.color.rgb = RGBColor(0, 0, 0)
    return table

# ===== CHAPTER TITLE =====
add_heading_styled('Chapter 2: Literature Review', level=1)

# ===== INTRO PARAGRAPH =====
add_para('This chapter presents a comprehensive review of the existing research on anomaly detection in cloud computing environments. The literature survey examines the theoretical foundations, methodological approaches, datasets, and practical implementations that have shaped the current state of the art. Rather than reviewing each paper in isolation, the chapter is organized thematically\u2014grouping related ideas, techniques, and challenges across studies\u2014to synthesize a coherent understanding of the field and identify the gaps that the proposed hybrid anomaly detection system aims to address.', indent=True)

# ===== 2.1 =====
add_heading_styled('2.1 Introduction to the Literature Survey', level=2)

add_para('The rapid growth of cloud computing has created unprecedented challenges in maintaining system reliability, performance, and security. Cloud environments are characterized by massive scale, dynamic workloads, and heterogeneous components that generate enormous volumes of operational data. Anomaly detection\u2014the process of identifying patterns that deviate significantly from expected behavior\u2014has emerged as a cornerstone capability for cloud operations, enabling early identification of failures, performance degradations, security breaches, and SLA violations.', indent=True)

add_para('Research in cloud anomaly detection spans multiple disciplines, including computer science, statistics, data mining, and operations research. Over the past decade, approaches have evolved from manual rule-based inspection and basic statistical thresholds to sophisticated machine learning and deep learning techniques. Despite these advances, significant challenges persist in areas such as scalability to high-dimensional data, adaptability to evolving system behavior, cross-system generalization, and the integration of multiple detection paradigms into cohesive, production-ready systems.', indent=True)

add_para('This literature review surveys key contributions that inform the design and development of the proposed hybrid anomaly detection system. The following themes are explored: (1) datasets and benchmarks for cloud anomaly detection, (2) data collection architectures and preprocessing pipelines, (3) types of anomalies in cloud systems, (4) traditional statistical and machine learning methods, (5) deep learning approaches for temporal anomaly detection, (6) pattern mining techniques, (7) cross-system and transfer learning approaches, (8) transformer-based language model approaches, (9) evaluation frameworks and metrics, and (10) key challenges, research gaps, and open problems. For each theme, the review draws from the following primary studies:', indent=True)

add_mixed_para([('Islam et al. (2025)', True, False), (': Anomaly Detection in Large-Scale Cloud Systems: An Industry Case and Dataset \u2014 introduces a high-dimensional telemetry dataset from IBM Cloud and demonstrates autoencoder-based anomaly detection models [1].', False, False)])

add_mixed_para([('Jahani and Amirkhizi (2024)', True, False), (': Anomaly Detection in Cloud Computing Workloads Based on Resource Usage \u2014 proposes Pattern-AD, a novel Apriori-based pattern mining method for detecting anomalies in cloud server resource usage [2].', False, False)])

add_mixed_para([('Zhao et al. (2025)', True, False), (': FusionLog: Cross-System Log-based Anomaly Detection via Fusion of General and Proprietary Knowledge \u2014 introduces a zero-label cross-system log anomaly detection method that fuses general and proprietary knowledge using semantic routing, meta-learning, and LLM-based collaborative distillation [3].', False, False)])

add_mixed_para([('Pospieszny et al. (2025)', True, False), (': ADALog: Adaptive Unsupervised Anomaly Detection in Logs with Self-attention Masked Language Model \u2014 proposes an adaptive unsupervised framework using transformer-based masked language modeling on raw unparsed logs with percentile-based adaptive thresholding [4].', False, False)])

# ===== 2.2 =====
add_heading_styled('2.2 Datasets and Benchmarks for Cloud Anomaly Detection', level=2)

add_para('A critical prerequisite for advancing anomaly detection research is the availability of high-quality, representative datasets. The effectiveness of any detection method depends heavily on the data used for training and evaluation. However, as Islam et al. (2025) observe, "there is a shortage of large-scale, real-world datasets available for benchmarking anomaly detection methods" [1]. This section reviews the key datasets and benchmarks discussed in the literature, highlighting their characteristics, strengths, and limitations.', indent=True)

add_heading_styled('2.2.1 Existing Benchmark Datasets for Telemetry-Based Detection', level=3)

add_mixed_para([('The Numenta Anomaly Benchmark (NAB)', True, False), (' comprises 57 one-dimensional time series collected from diverse sources such as web traffic, power consumption, and sensor readings. Each dataset contains an average of 6,303 rows, with sizes ranging from 1,127 to 22,695 rows. While NAB is recognized for its utility in evaluating real-time anomaly detection algorithms on streaming data, the authors note that it has "technical weaknesses such as missing values and varying data distributions, limiting its practical utility for high-dimensional anomaly detection tasks" [1].', False, False)], indent=True)

add_mixed_para([('The Microsoft Cloud Monitoring Dataset', True, False), (' consists of 67 one-dimensional time series derived from production telemetry signals, including metrics such as database query rates, service API latency, and application crash rates. With an average of 3,757 rows per dataset (ranging from 176 to 20,160 rows), the authors conclude that "its small scale and low dimensionality limit its suitability for modeling complex relationships in high-dimensional cloud telemetry environments" [1].', False, False)], indent=True)

add_mixed_para([('The Exathlon Dataset', True, False), (' represents a step forward in scale and dimensionality, containing 93 traces from repeated executions of large-scale stream processing jobs on an Apache Spark cluster. Each trace includes 2,283 metrics. However, Islam et al. note that "it focuses on a fixed set of repeated streaming tasks, which may limit its applicability for capturing the complexities and variability of dynamic cloud environments" [1].', False, False)], indent=True)

add_heading_styled('2.2.2 The IBM Cloud Telemetry Dataset', level=3)

add_para('To address the limitations of existing benchmarks, Islam et al. (2025) introduce a novel large-scale dataset collected from the IBM Cloud Console\u2014the primary web interface and orchestrator for IBM Cloud [1]. The IBM Cloud is a public cloud infrastructure operating across a global network of over 60 data centers, with the Console deployed across seven production data centers. The Console employs a microservices architecture, with each microservice generating millions of daily logs and telemetry records.', indent=True)

add_para('The dataset was collected over approximately 4.5 months (January 22, 2024, to June 7, 2024) and is distinguished by its exceptional scale: it comprises 39,365 rows (each representing a 5-minute aggregation interval) and 117,448 columns of aggregated response-time telemetry. The columns encode information about datacenter location, host microservice, API endpoint, HTTP request method, HTTP response status code, and aggregate statistical function (minimum, maximum, median, average, count, standard deviation, skewness, and kurtosis). Approximately 91% of cells contain null values due to the sparsity inherent in datasets where most endpoint\u2013datacenter\u2013method combinations are inactive at any given time [1].', indent=True)

add_heading_styled('2.2.3 The Bitbrains VM Workload Dataset', level=3)

add_para('Jahani and Amirkhizi (2024) evaluate their Pattern-AD method using the GWA-T-12 dataset from Bitbrains, "a service provider specializing in managed hosting and business computing for enterprises" [2]. The dataset includes performance benchmarks from 1,750 virtual machines hosted in a distributed data center. Clients of Bitbrains include major financial institutions such as ING (banking), ICS (credit card operations), and Aegon (insurance), with hosted applications focused on financial reporting and debt settlement. The monitored resource metrics include CPU usage, hard disk activity, RAM consumption, and network throughput, recorded as time series data [2].', indent=True)

add_heading_styled('2.2.4 Log-Based Benchmark Datasets', level=3)

add_mixed_para([('HDFS (Hadoop Distributed File System)', True, False), (' is described by Zhao et al. (2025) as logs that "record operations on the distributed file system, including file access, data replication, and node status" [3]. The dataset comprises 11,175,629 log lines organized into 575,061 log sequences, of which 558,223 are normal and 16,838 are anomalous. Anomalies are identified via handcrafted labeling rules, and logs are sliced into traces according to block IDs [3].', False, False)], indent=True)

add_mixed_para([('BGL (BlueGene/L)', True, False), (' is an open dataset from the BlueGene/L supercomputer at Lawrence Livermore National Labs, featuring 131,072 processors and 32,768 GB of memory [3][4]. BGL logs capture hardware status, task scheduling, and the execution of parallel computing tasks. Pospieszny et al. (2025) report that after cleaning, the BGL dataset contained "211,504 logs, 16,099 unique normal logs and 97 anomalies" [4]. The dataset has 4,747,963 log lines and 85,576 log sequences (49,273 normal, 36,303 anomalous) [3].', False, False)], indent=True)

add_mixed_para([('Thunderbird and Spirit', True, False), (' are both derived from high-performance computing clusters and are used by Pospieszny et al. (2025). After cleaning, Thunderbird contained "278,960 logs, 35,485 unique normal logs and 1,019 anomalies," while Spirit contained "524,473 logs, 5,622 unique normal logs and 55 anomalies" [4]. These datasets "differ in terms of log volume, granularity, patterns, event frequency, and foremost nature of anomalous events" [4].', False, False)], indent=True)

add_mixed_para([('OpenStack', True, False), (' logs "document operations, events, and errors across various cloud platform components" and were "generated on CloudLab\u2014a flexible research infrastructure for cloud computing" [3]. The dataset includes 207,820 log lines and 3,367 log sequences (2,490 normal, 877 anomalous) [3].', False, False)], indent=True)

add_heading_styled('2.2.5 The Challenge of Ground Truth Labeling', level=3)

add_para('A recurring theme across the literature is the difficulty of establishing ground truth labels for anomaly detection. Islam et al. (2025) describe a multi-source labeling approach, combining data from three distinct sources: (1) an Issue Tracker focused on customer-impacting events such as service disruptions; (2) a Test Log recording alerts from failures in synthetic UI test cases or heartbeat signal disruptions; and (3) an Instant Messenger monitoring of IBM Operations team communications. Through this process, the authors identified a total of 25 anomalies: 3 from the Issue Tracker, 11 from the Test Log, and 11 from the Instant Messenger [1].', indent=True)

add_para('The authors acknowledge a key construct validity concern: "some abnormal behavior may not affect end-users (e.g., due to high-availability mechanisms), further complicating the identification of true incidents" [1]. Zhao et al. (2025) highlight a related challenge for log-based methods: "obtaining accurate labels is a scarce and complex task" because "anomaly logs are often buried among a large amount of normal logs" [3]. This scarcity of labeled data motivates the development of zero-label and unsupervised approaches.', indent=True)

# ===== 2.3 =====
add_heading_styled('2.3 Data Collection Architectures and Preprocessing Pipelines', level=2)

add_para('The architecture for collecting, processing, and transforming raw system data into features suitable for anomaly detection is a critical but often underappreciated aspect of cloud monitoring systems. The reviewed literature provides insights into several distinct approaches to this challenge.', indent=True)

add_heading_styled('2.3.1 Publish/Subscribe Architecture with Redis', level=3)

add_para('Islam et al. (2025) describe a sophisticated data pipeline built around a Publish/Subscribe (Pub/Sub) mechanism using Redis for managing the high-volume telemetry data generated by the IBM Cloud Console\'s microservices [1]. The microservices publish their logs through a Redis Pub/Sub system, and a sub-pipeline called "Firehose" subscribes to this stream, continuously receiving log data in Zipkin format (later upgraded to OpenTelemetry format). Containerized microservices, managed by Kubernetes, connect to Firehose to perform Extract, Transform, and Load (ETL) operations, storing the processed data in IBM Cloud Object Store (COS) [1]. This event-driven architecture provides several important benefits for large-scale cloud monitoring: low-latency data ingestion, decoupled components that can scale independently, and resilience to individual component failures.', indent=True)

add_heading_styled('2.3.2 Temporal Aggregation: The 5-Minute Window', level=3)

add_para('A key preprocessing decision described by Islam et al. (2025) is the aggregation of telemetry data into 5-minute intervals aligned with astronomical time. The choice of a 5-minute window was "based on feedback from the IBM Ops team to reduce noise and improve data usability" [1]. Within each interval, eight aggregation functions are applied to the response time data: minimum, maximum, median, average, count, standard deviation, skewness, and kurtosis. This temporal aggregation serves multiple purposes: it reduces data volume for computational tractability, smooths out high-frequency noise, captures distributional characteristics of the data within each window, and creates consistent-length feature representations suitable for neural network input [1].', indent=True)

add_heading_styled('2.3.3 Feature Extraction Through Discretization', level=3)

add_para('Jahani and Amirkhizi (2024) take a fundamentally different approach to preprocessing through discretization\u2014transforming continuous resource usage metrics into discrete symbolic representations [2]. Their feature extraction process involves three sub-steps: (1) removing redundant features where no changes have occurred; (2) handling non-standard values such as "infinity" by removing affected rows or columns based on frequency thresholds; and (3) discretization, where features with five or fewer unique values receive symbolic labels, and features with more than five unique values undergo equal-width binning (e.g., CPU usage 1\u201320% becomes CPU1, 20\u201340% becomes CPU2, etc.) [2]. This discretization approach enables the application of pattern mining algorithms designed for categorical data.', indent=True)

add_heading_styled('2.3.4 Log Parsing Versus Parser-Free Approaches', level=3)

add_para('A significant methodological divide in the literature concerns whether system logs should be parsed into structured event templates before analysis, or processed in their raw form. Parsing-based approaches are used by Zhao et al. (2025), who employ the classic log parsing technique Drain to "process unstructured raw logs from various systems and extract log events" [3]. Events are then encoded into semantic embedding vectors for downstream analysis.', indent=True)

add_para('Parser-free approaches are advocated by Pospieszny et al. (2025), who propose a "lightweight cleaning procedure that avoids parsing" [4]. Instead of extracting structured templates, ADALog applies minimal transformations: removing timestamps, splitting compound tokens, replacing file paths with generic tokens, and substituting numerical values and addresses with placeholder tokens. The authors note that parsing-based strategies are "prone to losing a significant amount of information in case of changes in log structure, resulting in brittle pipelines that fail to handle new or evolving formats" [4]. This divide reflects a fundamental trade-off between the information-rich but fragile nature of parsed representations and the robuster but potentially noisier approach of working with raw logs.', indent=True)

# ===== 2.4 =====
add_heading_styled('2.4 Taxonomy of Anomaly Types in Cloud Systems', level=2)

add_para('Understanding the different types of anomalies that can occur in cloud systems is essential for designing effective detection methods. The literature identifies several categories of anomalies, each requiring different analytical approaches.', indent=True)

add_heading_styled('2.4.1 Point Anomalies', level=3)

add_para('Jahani and Amirkhizi (2024) define point anomalies as "random and unpredictable irregularities" where a single data point falls outside the expected range defined by the model [2]. In cloud environments, examples include sudden spikes in CPU usage, unexpected peaks in network throughput, or individual error rate readings that are several standard deviations above the historical norm. Islam et al. (2025) provide concrete evidence of point anomalies in their IBM Cloud dataset, demonstrating that the distribution of 5XX error counts exhibits a "right-skewed distribution, with a few timestamps exhibiting very high counts" [1].', indent=True)

add_heading_styled('2.4.2 Contextual Anomalies', level=3)

add_para('Jahani and Amirkhizi (2024) describe contextual anomalies where "patterns are derived from time series data, and any new observations falling outside of these patterns are deemed abnormal" [2]. A data point that is normal in one context may be anomalous in another. Pospieszny et al. (2025) reveal contextual anomalies at the token level within individual logs. Their heatmap analysis shows that "normal logs exhibit higher prediction probabilities concentrated in contiguous regions, particularly in the middle-to-late token positions," while "anomalous logs display fragmented and irregular patterns, characterized by scattered low-probability regions" [4].', indent=True)

add_heading_styled('2.4.3 Collective Anomalies', level=3)

add_para('Jahani and Amirkhizi (2024) define collective anomalies as "a set of observations that collectively deviate from the overall pattern of observations. Individually, these observations may be classified as normal or abnormal states. However, they are considered abnormal only when they manifest collectively" [2]. Examples include gradual memory leaks, where each individual reading is within normal range but the trend indicates an impending failure, or sequences of login attempts from different IP addresses that individually appear benign but collectively suggest a coordinated attack.', indent=True)

add_heading_styled('2.4.4 Cross-System Anomaly Patterns', level=3)

add_para('Zhao et al. (2025) introduce a novel categorization relevant to multi-system environments, distinguishing between general logs and proprietary logs [3]. General logs "comprise entries that exhibit consistent semantic or structural characteristics across multiple systems, thereby reflecting shared operational patterns." Proprietary logs "consist of entries unique to a particular system, characterized by distinct semantics or formats that capture its specific behaviors" [3]. For example, a timeout event may appear across different systems (general), while a DataNode block-file offset change is unique to HDFS (proprietary). This categorization has important implications for understanding how anomaly patterns transfer across systems.', indent=True)

add_heading_styled('2.4.5 The Challenge of Anomaly Discrimination', level=3)

add_para('Islam et al. (2025) raise an important practical distinction between types of anomalies based on their operational impact. Their analysis reveals that some anomalies detected by the models are "genuine deviations from normal behavior" but do not correspond to any recorded issues because they were "mitigated by measures such as redirecting traffic to healthy instances as a high availability strategy" [1]. The authors frame the distinction between customer-impacting anomalies and automatically resolved ones as "an open challenge" that, if solved, "would reduce the burden on operations teams, particularly when triaging alerts during off-hours" [1].', indent=True)

# ===== 2.5 =====
add_heading_styled('2.5 Statistical and Traditional Machine Learning Methods', level=2)

add_para('The literature surveys several established statistical and machine learning methods for anomaly detection, evaluating their applicability to cloud workload data. This section reviews these methods as discussed across the primary studies.', indent=True)

add_heading_styled('2.5.1 Distance-Based Methods: K-Nearest Neighbors (KNN)', level=3)

add_para('Jahani and Amirkhizi (2024) evaluate KNN as a baseline method, describing it as "a supervised learning approach utilized for classifying multi-class or two-class data" that is "non-parametric, meaning it does not make assumptions about the underlying data distribution" [2]. In their experimental evaluation using the Bitbrains dataset, KNN achieved a recall of 0.697 and accuracy of 0.506, with 621 true positives and 569 false positives out of the test set [2]. The authors attribute the relatively modest performance to KNN\'s difficulty in handling cases where "data points are not close to each other, but still need to be in a group" [2].', indent=True)

add_heading_styled('2.5.2 Clustering-Based Methods: K-Means', level=3)

add_para('K-Means was evaluated by Jahani and Amirkhizi (2024), achieving accuracy of 0.581 and precision of 0.878, performing second-best among the baseline methods [2]. The authors note that K-Means, "like the SVM method, is suitable for data that can be linearly separated, while in the selected data set, because all cases of attacks are classified as abnormal and other cases as normal, linear separation is almost impossible" [2]. This limitation highlights the challenge of applying geometric clustering assumptions to security-oriented anomaly detection data where the boundary between normal and anomalous classes may be highly non-linear.', indent=True)

add_heading_styled('2.5.3 Tree-Based Methods: Isolation Forest', level=3)

add_para('The Isolation Forest method, evaluated by Jahani and Amirkhizi (2024), operates on the principle of isolating anomalies rather than profiling normal behavior. The algorithm constructs isolated trees from smaller training data samples and then computes anomaly scores based on how easily a data point can be isolated [2]. Despite its theoretical appeal, Isolation Forest performed poorest among the baselines, achieving only 0.460 accuracy with zero precision\u2014meaning it identified all test samples as one class [2]. The authors explain that this method\'s reliance on isolated pattern matching "often causes the new event to be very similar to one of the patterns in the random forest and reduces its accuracy" [2].', indent=True)

add_heading_styled('2.5.4 Statistical Methods: S-ESD and SH-ESD', level=3)

add_para('Jahani and Amirkhizi (2024) discuss two important statistical methods. Seasonal ESD (S-ESD) utilizes time series decomposition to isolate the seasonal component within a dataset and then applies the Extreme Studentized Deviate test on the residual component to identify anomalies. However, the authors note that "S-ESD may not be effective for datasets with a high proportion of anomalies" [2]. Seasonal Hybrid ESD (SH-ESD), originally developed at Twitter for web traffic anomaly detection, is designed specifically for "time series datasets characterized by a relatively high proportion of anomalies" [2], addressing the limitation of the standard S-ESD approach. These temporal statistical methods represent an important middle ground between simple threshold-based detection and complex machine learning models.', indent=True)

# ===== 2.6 =====
add_heading_styled('2.6 Deep Learning Approaches for Temporal Anomaly Detection', level=2)

add_para('Deep learning methods represent the most sophisticated approaches to anomaly detection in cloud systems, offering the ability to capture complex non-linear dependencies and temporal patterns in high-dimensional data.', indent=True)

add_heading_styled('2.6.1 ANN-Based Autoencoder', level=3)

add_para('Islam et al. (2025) implement an ANN (Artificial Neural Network) Autoencoder based on Multi-Layer Perceptrons as the simpler of their two detection models [1]. The architecture consists of an input layer of 2,410 dimensions (derived from selecting only 5XX HTTP error code features with the "count" aggregate function, plus four seasonality features using sine and cosine trigonometric functions to capture weekly and daily periodicity). A series of dense layers progressively compress the data through layers of 128 and 64 neurons, each followed by Leaky ReLU activations, batch normalization, and dropout for regularization, down to a latent space of 14 neurons. The decoder mirrors the encoder, expanding back to 2,410 dimensions. The model has approximately 640,000 trainable parameters [1].', indent=True)

add_para('The autoencoder operates on a semi-supervised principle: trained exclusively on normal data (five weeks from January 26 to February 29, 2024), it learns to compress and reconstruct normal patterns. When presented with anomalous data during the test period (March 1 to May 31, 2024), the reconstruction error increases, signaling potential anomalies [1].', indent=True)

add_heading_styled('2.6.2 GRU-Based Autoencoder', level=3)

add_para('The second model presented by Islam et al. (2025) is a GRU (Gated Recurrent Unit) Autoencoder, designed to capture temporal dependencies in the sequential telemetry data [1]. The architecture features seven stacked GRU layers that compress the 2,410-feature sequential input into a latent space of 14 features, with each GRU layer using 16 units with ReLU activation. The decoder mirrors the encoder with seven decoder GRU layers that reconstruct the original sequence. The model has approximately 18 million trainable parameters\u2014roughly 28 times more than the ANN autoencoder [1]. The GRU architecture was chosen for its efficiency in modeling sequential data, and in prior work "could detect anomalies up to 20 minutes earlier than previous monitoring systems and significantly reduced false alerts" [1].', indent=True)

add_heading_styled('2.6.3 Anomaly Likelihood Function', level=3)

add_para('Rather than using a simple threshold on reconstruction error, Islam et al. (2025) employ an anomaly likelihood function that adds statistical rigor to the detection process [1]. The function maintains a rolling window of the last W error values and models them as a normal distribution. At each time step, the empirical mean and standard deviation are computed over the long-term window W, and a short-term mean is computed over a smaller window W\u2032. The anomaly likelihood is then computed using the Gaussian tail probability. Parameters (Lt = 0.9996, W = 30, W\u2032 = 2) were selected through grid search over the hyperparameter space [1]. This likelihood-based approach offers an advantage over raw threshold-based detection by accounting for the recent history and variability of reconstruction errors.', indent=True)

add_heading_styled('2.6.4 LSTM and RNN-Based Methods', level=3)

add_para('Zhao et al. (2025) survey several influential deep learning methods in the log domain. DeepLog "employs LSTM networks to model normal log template index sequences and identifies anomalies when new logs deviate from these learned patterns" [3]. However, Pospieszny et al. (2025) note that "DeepLog\'s restriction to sequential modelling and log parsing hinders its applicability in distributed systems with asynchronous logs or unordered sequences" [4]. LogAnomaly "extends unsupervised detection by capturing sequential and quantitative anomalies from semantic log embeddings" but "is constrained to parsing-based preprocessing and is therefore not as versatile to different log formats" [4]. These limitations of sequence-dependent methods motivate the development of sequence-agnostic approaches.', indent=True)

add_heading_styled('2.6.5 Experimental Results from Autoencoder Models', level=3)

add_para('Islam et al. (2025) report the following performance results on the IBM Cloud dataset [1]:', indent=True)

add_table(
    ['Model', 'TP', 'TN', 'FP', 'FN', 'NAB (Standard)', 'NAB (Low FN)'],
    [
        ['GRU AE', '8', '25,450', '71', '959', '6.06', '14.57'],
        ['ANN AE', '8', '25,445', '76', '959', '4.61', '13.60'],
    ]
)

add_para('Both models detected only 6 out of 19 anomalies in the test period, with notably low NAB scores. Neither model detected any of the 7 Test Log anomalies, and both detected only 1 of 3 Issue Tracker anomalies. The authors interpret these results candidly: "A test of commonly used anomaly detection models shows low performance, with only 6 anomalies detected out of 19" [1], framing this as a call "to develop more sophisticated models to address this issue" [1]. This underperformance on real-world large-scale data underscores the gap between laboratory results and production deployment.', indent=True)

# ===== 2.7 =====
add_heading_styled('2.7 Pattern Mining Approaches for Anomaly Detection', level=2)

add_para('Pattern mining offers an alternative paradigm to statistical and neural network-based methods by framing anomaly detection as a problem of discovering and matching discrete patterns in the data. Jahani and Amirkhizi (2024) make a significant contribution in this area with their Pattern-AD method [2].', indent=True)

add_heading_styled('2.7.1 The Pattern-AD Algorithm', level=3)

add_para('The Pattern-AD algorithm is structured in three main phases [2]. Phase 1 (Data Preprocessing) includes feature extraction and discretization. Phase 2 (Model Construction) uses the Apriori data mining algorithm to discover frequent patterns in the discretized training data, with a minimum support value of 2. Patterns are filtered for valid patterns containing at least one label indicating normal (A0) or abnormal (A1) state, then divided into normal and abnormal pattern sets. Phase 3 (Model Testing) discretizes each test sample and compares it against the mined patterns for classification [2].', indent=True)

add_heading_styled('2.7.2 Performance Results', level=3)

add_table(
    ['Algorithm', 'Recall', 'Accuracy', 'Precision', 'F-Measure'],
    [
        ['Pattern-AD', '1.000', '0.99976', '0.99953', '0.99976'],
        ['KNN', '0.697', '0.506', '0.522', '0.596'],
        ['K-Means', '0.341', '0.581', '0.878', '0.450'],
        ['Isolation Forest', '0.460', '0.460', '0.000', '0.000'],
    ]
)

add_para('Pattern-AD achieved near-perfect performance across all metrics, significantly outperforming the baseline methods. The confusion matrix showed 851 true positives and 816 true negatives, with zero false positives and zero false negatives [2]. The authors attribute this performance to "the use of frequent patterns with the number of repetitions equal to the minimum number of two" [2].', indent=True)

add_heading_styled('2.7.3 Robustness to Missing Values and Limitations', level=3)

add_para('A distinctive feature of Pattern-AD is its robustness to missing values, maintaining high accuracy (0.987) even when test data contains null values. The method is "completely independent of the length of the pattern and can be trained and used even with the null value in the data set" [2]. However, the primary limitation is execution time\u2014approximately 3 minutes for 1,668 test samples, translating to about 1.5 seconds per individual event, which is significantly slower than baseline methods [2]. This trade-off between accuracy and computational cost echoes the central theme of this dissertation.', indent=True)

# ===== 2.8 =====
add_heading_styled('2.8 Cross-System and Transfer Learning Approaches', level=2)

add_para('A major challenge in anomaly detection is the deployment of models across different systems, where labeled data may be scarce or unavailable. This section examines approaches that address cross-system generalization.', indent=True)

add_heading_styled('2.8.1 The Cross-System Challenge', level=3)

add_para('Zhao et al. (2025) identify the fundamental problem: "Different systems are typically maintained by different developers, so logs often exhibit inconsistencies in naming, format, and terminology. Even when logs are semantically equivalent, their expressions may differ markedly across systems" [3]. Furthermore, "each system implements unique functionality, it produces system-specific log entries that are absent in other systems" [3]. Existing cross-system methods rely on either transfer learning or meta-learning, but transfer learning methods "guarantee performance only under specific assumptions and may face substantial difficulties when the distribution discrepancy is significant" [3].', indent=True)

add_heading_styled('2.8.2 The FusionLog Framework', level=3)

add_para('To overcome these limitations, Zhao et al. (2025) propose FusionLog, "a novel zero-label cross-system log-based anomaly detection method that effectively achieves the fusion of general and proprietary knowledge, enabling cross-system generalization without any labeled target logs" [3]. The framework comprises three core components:', indent=True)

add_mixed_para([('Training-free Semantic Routing: ', True, False), ('A cosine-similarity-based router dynamically partitions unlabeled target logs into "general logs" and "proprietary logs" based on their semantic similarity to the source system\'s event embeddings. The sequence-level similarity is computed by taking the minimum event-level similarity (the "bottleneck event"), and a threshold \u03c4 determines the partition [3].', False, False)], indent=True)

add_mixed_para([('Small Model Based on System-Agnostic Representation Meta-Learning: ', True, False), ('For general logs, FusionLog employs a small model consisting of a GRU-based feature extractor with an attention mask layer, an anomaly classifier, and a domain classifier. The model is trained using adversarial unsupervised domain adaptation combined with meta-learning to extract system-agnostic general knowledge [3].', False, False)], indent=True)

add_mixed_para([('Multi-Round Collaborative Knowledge Distillation and Fusion: ', True, False), ('For proprietary logs, FusionLog employs an iterative process combining a Large Language Model (Qwen3) with the small model. The LLM generates pseudo-labels through retrieval-augmented generation (RAG), and a data selection module filters "clean" and "noisy" samples based on label agreement, with a dynamic confidence threshold that "significantly enhances the efficiency of knowledge distillation by preventing training stagnation" [3].', False, False)], indent=True)

add_heading_styled('2.8.3 FusionLog Performance', level=3)

add_para('Under fully zero-label conditions, FusionLog achieves F1-scores exceeding 90% across all four cross-system transfer settings, significantly outperforming state-of-the-art cross-system methods [3]. Notably, without proprietary knowledge injection, the small model performed poorly on proprietary logs (F1-score = 54), but after injection, performance increased dramatically to F1-score = 89 [3]. This demonstrates the critical importance of addressing the general\u2013proprietary knowledge gap. FusionLog achieves an inference speed of approximately 0.084 ms per input log sequence and requires approximately 22 minutes for training in the HDFS to BGL experiment [3].', indent=True)

# ===== 2.9 =====
add_heading_styled('2.9 Transformer-Based Language Model Approaches', level=2)

add_para('The application of transformer-based language models to log anomaly detection represents a paradigm shift from traditional sequence-based and parsing-dependent methods.', indent=True)

add_heading_styled('2.9.1 The ADALog Framework', level=3)

add_para('Pospieszny et al. (2025) propose ADALog, "an adaptive, unsupervised anomaly detection framework designed for practical applicability across diverse real-world environments" [4]. Unlike traditional methods, ADALog "operates on individual unstructured logs, extracts intra-log contextual relationships, and performs adaptive thresholding on normal data" [4], eliminating the need for log parsing, strict sequence dependencies, or labeled data.', indent=True)

add_para('The framework is built upon the DistilBERT architecture, "a streamlined variant of BERT, designed to capture intricate contextual relationships while reducing computational overhead" [4]. The approach operates in three phases. In Phase 1, DistilBERT is fine-tuned on normal log entries using a Masked Language Modeling (MLM) objective, where 15% of tokens are randomly masked and the model is trained to predict them. In Phase 2, the fine-tuned model is applied to a validation set of normal logs, and the adaptive threshold is set at the 90th percentile of the anomaly score distribution. In Phase 3, each test log entry\'s anomaly score is compared against the threshold for classification [4].', indent=True)

add_heading_styled('2.9.2 ADALog Performance', level=3)

add_table(
    ['Dataset', 'Precision', 'Recall', 'F1-Score'],
    [
        ['BGL', '0.91', '0.93', '0.92'],
        ['Thunderbird', '0.90', '1.00', '0.94'],
        ['Spirit', '0.92', '0.98', '0.95'],
    ]
)

add_para('These results are particularly notable as ADALog achieves them in a fully unsupervised manner without any labeled anomaly data, sequence dependencies, or log parsing. On Thunderbird, ADALog achieves perfect recall (1.00), meaning it detects every anomalous event. The persistent strength across all three datasets points to "a capacity for learning generalizable representations of normal log behavior, rather than overfitting to idiosyncratic token patterns or superficial data traits" [4].', indent=True)

add_heading_styled('2.9.3 The Importance of Domain-Specific Fine-Tuning', level=3)

add_para('A critical finding from Pospieszny et al. (2025) is that "without domain-specific fine-tuning, the model\'s outputs were nearly random, as it failed to capture the subtle syntactic and semantic patterns inherent in system logs" [4]. General text pretraining "does not suffice for the unique demands of log analysis since system logs often contain specialized tokens, hardware or software specific message formats, and recurring patterns of normal behavior that are absent in typical pretraining corpora" [4]. By fine-tuning on normal log data, the model learns log-specific regularities, reducing false positives and significantly enhancing recall.', indent=True)

add_heading_styled('2.9.4 Token Position Analysis and Explainability', level=3)

add_para('ADALog provides a unique contribution through its token-level explainability analysis. Heatmap visualizations reveal that "anomalies are often associated with localized disruptions in token prediction probabilities within individual logs, particularly in the middle-to-late token positions where contextual dependencies are strongest" [4]. BGL logs have "well-organized system events and rather homogeneous prefixes," making initial tokens highly predictable even in anomalous cases, while anomalies appear as deviations in central and latter tokens. Thunderbird logs show "reduced confidence in prediction dramatically after the 20\u201330th token positions," and Spirit logs exhibit "high prediction probabilities for static metadata at the beginning, with anomalies occurring in areas that contain dynamic variables" [4]. This token-level analysis enhances both the interpretability and trustworthiness of the detection system.', indent=True)

add_heading_styled('2.9.5 Other Transformer-Based Methods', level=3)

add_para('Zhao et al. (2025) survey several related transformer-based approaches. LogBERT "utilizes BERT and a masked language modeling task to detect anomalies within sequences" but has been "criticized for data leakage during evaluation" [4]. LogELECTRA "introduces an adversarial token replacement objective" but is "dependent on log parsing like Drain, which introduces risk of information loss" [4]. LogRobust "uses TF-IDF and word embeddings to encode logs as semantic vectors" [3]. RAGLog "leverages a Retrieval-Augmented LLM integrated with a vector database" but is "highly sensitive to prompt design and the quality of retrieved positive examples" [3]. These limitations of existing approaches highlight the distinctive advantages of ADALog\'s parser-free, sequence-agnostic, and fully unsupervised design.', indent=True)

# ===== 2.10 =====
add_heading_styled('2.10 Evaluation Frameworks and Metrics', level=2)

add_para('The choice of evaluation metrics significantly influences the assessment of anomaly detection methods. All four reviewed studies employ the standard confusion matrix framework with derived metrics including Precision, Recall/Sensitivity, Accuracy, and F-Measure/F1-Score [1][2][3][4]. Zhao et al. (2025) formally define these as: Precision = TP/(TP+FP), Recall = TP/(TP+FN), and F1 = 2\u00b7Precision\u00b7Recall/(Precision+Recall) [3].', indent=True)

add_para('Islam et al. (2025) additionally employ the Numenta Anomaly Benchmark (NAB) score, which "rewards early detection (TP) within an anomaly window and penalizes false positives and false negatives" [1]. Key features include window-based evaluation (detecting just one instance within an anomaly window counts as a single TP), early detection reward, and configurable cost profiles\u2014"Standard" (balanced) and "Reward Low FN" (harsher false negative penalty) [1].', indent=True)

add_para('Pospieszny et al. (2025) introduce a notable evaluation approach by using the anomaly score distribution itself to determine the classification threshold. Their 90th percentile adaptive thresholding ensures the threshold "is determined entirely by normal behavior" [4], avoiding the need for labeled anomaly data during threshold calibration and providing "robust unsupervised separation of normal and anomalous logs" [4].', indent=True)

# ===== 2.11 =====
add_heading_styled('2.11 Key Challenges and Open Problems', level=2)

add_para('The reviewed literature identifies several persistent challenges in cloud anomaly detection that motivate the proposed hybrid approach.', indent=True)

add_mixed_para([('High Dimensionality: ', True, False), ('Islam et al. (2025) identify high dimensionality as a primary challenge: "many existing methods struggle to maintain accuracy in the presence of this \'curse of dimensionality,\' which hampers both performance and precision" [1]. Their IBM Cloud dataset, with approximately 110,000 features, exemplifies this challenge [1].', False, False)], indent=True)

add_mixed_para([('Non-Stationarity and Concept Drift: ', True, False), ('Cloud systems are "inherently non-stationary: the hardware and software stacks are constantly evolving, new features are regularly introduced, and the number of active users and their workloads fluctuate over time" [1]. ADALog addresses this through adaptive thresholding where "the model dynamically adapts to evolving system behaviors" [4].', False, False)], indent=True)

add_mixed_para([('The Label Scarcity Problem: ', True, False), ('Zhao et al. (2025) state that "in real-world web systems, obtaining accurate labels is a scarce and complex task" because "anomaly logs are often buried among a large amount of normal logs" [3]. This motivates unsupervised methods like ADALog [4], semi-supervised autoencoders [1], and zero-label methods like FusionLog [3].', False, False)], indent=True)

add_mixed_para([('Cross-System Generalization: ', True, False), ('The challenge of deploying models across different systems is highlighted by Zhao et al. (2025), who identify "the pronounced disparity in proprietary knowledge across different systems" as "a significant barrier to effective cross-system log-based anomaly detection" [3].', False, False)], indent=True)

add_mixed_para([('Scalability and Computational Cost: ', True, False), ('Islam et al. (2025) report that hyperparameter tuning "demanded significant computational resources" [1]. Pattern-AD requires 3 minutes for 1,668 samples [2]. FusionLog requires 22 minutes for training [3]. Pospieszny et al. acknowledge transformer-based approaches "may not be readily applicable for real-time anomaly detection in low-latency environments" [4].', False, False)], indent=True)

add_mixed_para([('The Parsing Dependency Problem: ', True, False), ('Pospieszny et al. (2025) highlight that "majority of the research and applications in the ML-driven log anomaly detection domain depend on parsers that rely on predefined structures leading to potential loss of critical rare information" [4].', False, False)], indent=True)

add_mixed_para([('Sequence Dependency Limitations: ', True, False), ('Many existing methods assume well-ordered log sequences, but logs "can be either normally sequential or partially or completely unstructured sequences" [4]. ADALog addresses this by operating on individual log entries rather than sequences [4].', False, False)], indent=True)

# ===== 2.12 =====
add_heading_styled('2.12 Comparative Analysis', level=2)

add_para('This section provides a comparative analysis of the four reviewed studies, highlighting their methodological approaches, key strengths, and limitations.', indent=True)

add_table(
    ['Aspect', 'Islam et al. (2025)', 'Jahani & Amirkhizi (2024)', 'Zhao et al. (2025)', 'Pospieszny et al. (2025)'],
    [
        ['Data Type', 'Numerical telemetry', 'Resource usage metrics', 'System event logs', 'System event logs'],
        ['Approach', 'ANN/GRU Autoencoders', 'Apriori pattern mining', 'Meta-learning + LLM', 'Transformer MLM'],
        ['Supervision', 'Semi-supervised', 'Supervised', 'Zero-label', 'Unsupervised'],
        ['Preprocessing', '5-min aggregation', 'Discretization', 'Drain log parsing', 'Lightweight cleaning'],
        ['Key Innovation', 'Large-scale IBM dataset', 'Null-tolerant patterns', 'Knowledge fusion', 'Parser-free adaptive'],
        ['Best F1-Score', '6.06 (NAB)', '0.99976', '>0.90', '0.92\u20130.95'],
    ]
)

doc.add_paragraph('')

add_table(
    ['Study', 'Key Strengths', 'Key Limitations'],
    [
        ['Islam et al. (2025)', 'Real-world production dataset; honest evaluation; multi-source ground truth', 'Low detection rate (6/19); high computational cost'],
        ['Jahani & Amirkhizi (2024)', 'Near-perfect accuracy; robust to missing values; interpretable', 'High execution time; smaller dataset evaluation'],
        ['Zhao et al. (2025)', 'Works without target labels; fuses general and proprietary knowledge', 'Requires LLM during training; threshold sensitivity'],
        ['Pospieszny et al. (2025)', 'No parsing/sequence dependencies; fully unsupervised; explainable', 'Higher computational cost; primarily offline processing'],
    ]
)

# ===== 2.13 =====
add_heading_styled('2.13 Research Gaps and Theoretical Foundations', level=2)

add_para('The comprehensive review of existing literature reveals several critical research gaps that the proposed hybrid anomaly detection system aims to address.', indent=True)

add_heading_styled('2.13.1 Identified Research Gaps', level=3)

add_mixed_para([('1. Lack of Dynamic Method Selection: ', True, False), ('Existing systems typically employ a single detection method uniformly. Islam et al.\'s results demonstrate that autoencoders alone detect only 6 out of 19 anomalies [1], while Pattern-AD achieves near-perfect accuracy at significant computational cost [2]. No existing system dynamically selects the most appropriate detection method based on current data characteristics\u2014a capability that the proposed dynamic decision engine addresses.', False, False)], indent=True)

add_mixed_para([('2. The Efficiency\u2013Accuracy Dilemma Without Resolution: ', True, False), ('The trade-off between accuracy and computational cost is well-documented across all four studies but remains unresolved. The proposed system\'s tiered approach (static \u2192 adaptive \u2192 ML) provides a principled resolution by escalating computational complexity only when simpler methods prove insufficient.', False, False)], indent=True)

add_mixed_para([('3. Limited Integration of Multiple Detection Paradigms: ', True, False), ('While Islam et al. categorize detection into supervised, unsupervised, and semi-supervised paradigms [1], no existing system integrates multiple paradigms under a single orchestrating engine. The proposed system\'s combination of static threshold detectors, adaptive rolling-window detectors, and machine learning models fills this gap.', False, False)], indent=True)

add_mixed_para([('4. Insufficient Attention to Practical Deployment: ', True, False), ('Pospieszny et al. note that transformer-based models "may not be readily applicable for real-time anomaly detection in low-latency environments" [4] and suggest a cloud-edge hybrid architecture as future work. The proposed system directly addresses deployment concerns by balancing detection sophistication with operational efficiency.', False, False)], indent=True)

add_mixed_para([('5. The Gap Between Benchmark and Production Performance: ', True, False), ('Islam et al.\'s candid evaluation showing only 6/19 anomaly detection on real-world IBM Cloud data [1] highlights the significant gap between benchmark results and production deployment, motivating the need for more robust and adaptive systems.', False, False)], indent=True)

add_heading_styled('2.13.2 Theoretical Foundations for the Proposed System', level=3)

add_para('The proposed hybrid anomaly detection system draws from several theoretical foundations identified in the literature: semi-supervised learning theory as demonstrated by autoencoder approaches trained exclusively on normal data [1]; pattern mining theory using frequent pattern discovery for baseline behavior models robust to incomplete data [2]; knowledge fusion and transfer principles capturing both general and proprietary system knowledge [3]; adaptive thresholding through dynamic calibration of detection boundaries based on normal behavior distributions [4]; and multi-paradigm integration reflecting the insight from all four studies that no single approach excels across all anomaly types and operational conditions.', indent=True)

# ===== 2.14 =====
add_heading_styled('2.14 Summary', level=2)

add_para('This chapter has presented a comprehensive thematic review of four key research contributions that form the literature foundation for this dissertation. The review has covered ten major themes\u2014datasets and benchmarks, data collection architectures, anomaly taxonomy, statistical and ML methods, deep learning approaches, pattern mining techniques, cross-system transfer learning, transformer-based language model approaches, evaluation frameworks, and challenges\u2014synthesizing evidence from all four studies to construct a coherent picture of the current state of cloud anomaly detection research.', indent=True)

add_para('Key findings from the reviewed literature include the following:', indent=True)

add_para('First, there is a significant gap between benchmark and production performance. While deep learning methods show promise on smaller benchmarks, Islam et al.\'s results on real-world IBM Cloud data (6/19 anomalies detected) reveal significant room for improvement, while Zhao et al. demonstrate that cross-system transfer remains challenging without addressing the general\u2013proprietary knowledge divide [1][3].', indent=True)

add_para('Second, the accuracy\u2013efficiency dilemma persists. Pattern-AD achieves near-perfect accuracy but at significant computational cost [2], autoencoders offer faster inference but lower detection rates [1], and transformer-based methods provide strong generalization but require substantial computational resources [4]. This trade-off motivates the dynamic, tiered approach proposed in this dissertation.', indent=True)

add_para('Third, multi-paradigm integration is essential. No single method excels across all anomaly types and operational conditions. The three-paradigm classification (supervised, unsupervised, semi-supervised) [1], the anomaly taxonomy (point, contextual, collective) [2], the general\u2013proprietary knowledge distinction [3], and the parsing versus parser-free debate [4] all point to the need for systems that can intelligently combine multiple approaches.', indent=True)

add_para('Fourth, the literature shows a clear evolution toward unsupervised and zero-label methods\u2014from semi-supervised autoencoders [1] to fully unsupervised transformer-based detection [4] to zero-label cross-system transfer [3]\u2014reflecting the practical reality that labeled anomaly data is scarce in production environments.', indent=True)

add_para('Fifth, modern cloud systems require adaptability and explainability in their detection methods. Systems are non-stationary and heterogeneous, requiring methods that adapt to changing conditions [1][4] while providing interpretable outputs that help operators understand and act on detected anomalies [4].', indent=True)

add_para('These findings directly inform the design of the proposed hybrid anomaly detection system, which integrates static, adaptive, and machine learning detection methods under a dynamic decision engine that selects the most appropriate method based on current data characteristics\u2014addressing the key research gaps identified in this review.', indent=True)

# ===== REFERENCES =====
add_heading_styled('References', level=2)

add_para('[1] M. S. Islam, M. S. Rakha, W. Pourmajidi, J. Sivaloganathan, J. Steinbacher, and A. Miranskyy, "Anomaly Detection in Large-Scale Cloud Systems: An Industry Case and Dataset," Dept. of Computer Science, Toronto Metropolitan University and IBM Canada Lab, January 2025.')

add_para('[2] A. Jahani and P. Jourabchi Amirkhizi, "Anomaly Detection in Cloud Computing Workloads based on Resource Usage," Faculty of Electrical and Computer Engineering, Sahand University of Technology, Tabriz, Iran, July 2024.')

add_para('[3] X. Zhao, T. Jia, M. He, X. Yang, and Y. Li, "FusionLog: Cross-System Log-based Anomaly Detection via Fusion of General and Proprietary Knowledge," Peking University, Beijing, China, 2025.')

add_para('[4] P. Pospieszny, W. Mormul, K. Szyndler, and S. Kumar, "ADALog: Adaptive Unsupervised Anomaly Detection in Logs with Self-attention Masked Language Model," NeuroEdge AI, Cognizant, May 2025.')

# Save
doc.save(r'd:\cloud-log-anomaly\Chapter_2_Literature_Review.docx')
print('Word document saved successfully!')
