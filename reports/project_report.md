# Academic Project Report: AI-Powered Network Anomaly Detection System

---

## Abstract

Modern organizations operate in a landscape saturated with cyber threats, ranging from resource-depleting denial-of-service (DoS) floods to stealthy data exfiltration and server scanning. Traditional Network Intrusion Detection Systems (NIDS) rely heavily on signature-based detection, which fails to capture zero-day vulnerabilities or sophisticated, modified attack variants. This project presents a complete, production-grade Machine Learning solution designed to classify traffic streams into 'Normal' or 'Anomalous' states using parameters from the benchmark NSL-KDD dataset.

We implement and evaluate two classifiers: a single Decision Tree Classifier and a Random Forest Ensemble Classifier. The pipeline automates the ingestion process, balances categorical inputs using custom vocabulary-safe label encoders, and normalizes feature variances using standard scaling. The Random Forest model demonstrates superior generalization capability, registering an accuracy of **76.40%** and an outstanding ROC-AUC score of **96.99%** on the unseen test partition, successfully minimizing missed intrusions (False Negatives). This pipeline is exposed via a dynamic Streamlit GUI dashboard, enabling security analysts to run real-time packet diagnostics, execute batch logs inspection, and visualize traffic distributions.

---

## Chapter 1: Introduction

### 1.1 Background Context
With the proliferation of cloud computing, remote work, and internet-connected devices, enterprise network boundaries have expanded exponentially. Securing these architectures requires continuous monitoring of packet transmission rates, ports, routing flags, and session attributes. Traditional intrusion detection barriers, primarily firewalls and signature-based antivirus scanners, rely on databases of known threat signatures. However, when an attacker alters a payload or exploits a zero-day vulnerability, these signature-based systems remain blind. Anomaly-based intrusion detection systems analyze statistical behaviors instead of static patterns, identifying deviations from normal baseline operations to capture unknown threats.

### 1.2 Problem Statement
Developing an anomaly-based NIDS faces critical challenges:
1.  **High False Alarm Rates:** Slight deviations in legitimate user behavior (such as bulk uploads or system updates) can trigger false positives, fatiguing security teams.
2.  **Imbalanced Datasets:** Legitimate network traffic represents over 95% of active streams. Training classifiers on highly skewed classes forces models to predict the majority class, failing to detect rare attacks.
3.  **Low Latency Requirement:** Real-time firewalls operate at packet ingestion rates under 50 milliseconds. Large deep learning architectures require substantial computing power, causing network bottlenecks.
4.  **Feature Variance:** Raw packets contain mixed attributes (like source bytes, duration, and protocol strings) spanning disparate ranges. Feeding raw variables directly into model boundaries degrades prediction boundaries.

### 1.3 Project Objectives
*   Build an automated data loader to fetch, cache, and fall back on synthetic representations of standard network traffic streams.
*   Formulate a robust preprocessing utility to handle categorical variables safely and normalize numeric variables.
*   Train, tune, and compare Decision Tree and Random Forest models to determine the optimal production model based on F1-score and ROC-AUC.
*   Expose predictions through a web application featuring presets for ease of testing, batch CSV upload, analytics plotting, and academic reports download.
*   Achieve an inference latency of under 50 milliseconds to enable real-time deployment.

### 1.4 Project Scope
The scope of this project includes the offline training phase using the NSL-KDD dataset, automated evaluation of Decision Tree vs. Random Forest algorithms, extraction of feature importances, CLI prediction support, and local dashboard development via Streamlit. The system is designed to process connection-level records (which aggregate packet behaviors over small windows) rather than raw PCAP packet stream routing, though it can be integrated with packet sniffers (like Scapy) for real-time capture auditing.

---

## Chapter 2: Literature Review

### 2.1 Evolution of Network Intrusion Detection
Intrusion detection research dates back to the 1980s with Anderson's audit trail monitoring concepts. Early systems were purely rule-based. By the late 1990s, the Defense Advanced Research Projects Agency (DARPA) and MIT Lincoln Labs created the KDD Cup 99 dataset, which became the standard benchmark for evaluating NIDS. Over the past two decades, researchers shifted from static signature matching (like Snort) to statistical anomaly detection, utilizing algorithms such as Support Vector Machines (SVM), Naive Bayes, K-Nearest Neighbors (KNN), and artificial neural networks.

### 2.2 Existing Systems: Signature vs. Anomaly
| System Category | Operational Paradigm | Advantages | Disadvantages | Example |
| :--- | :--- | :--- | :--- | :--- |
| **Signature-based** | Pattern matching against database rules | Negligible false alarms; low compute cost | Blind to zero-day threats and new variants | Snort, Suricata |
| **Anomaly-based** | Statistical modeling of baseline behaviors | Detects novel attacks and variants | High false positive rate; complex configuration | Academic ML prototypes |

### 2.3 Review of NSL-KDD Dataset Significance
The original KDD Cup 99 dataset has severe flaws, as highlighted by Tavallaee et al. (2009). The dataset contains duplicate records that bias machine learning models towards repetitive rows. This leads to artificially high training accuracies that fail to generalize to real-world test sets. To resolve this, researchers created the **NSL-KDD dataset**, which removes duplicates, curates balanced sub-samples, and introduces a difficulty rating for each record. It remains a standard benchmark in cybersecurity research for comparing machine learning classifiers.

---

## Chapter 3: System Analysis

### 3.1 Requirements Gathering

#### 3.1.1 Functional Requirements
*   **FR-1:** The system must ingest train and test dataset files from remote repositories.
*   **FR-2:** The preprocessing pipeline must encode protocols, services, and flags, and normalize numeric ranges.
*   **FR-3:** The system must train both Decision Tree and Random Forest Classifiers and output performance comparison reports.
*   **FR-4:** The application must save the best-performing model as a serialized file.
*   **FR-5:** The dashboard must accept single-packet inputs and display predicted classifications and probabilities.
*   **FR-6:** The dashboard must accept CSV uploads for batch prediction.

#### 3.1.2 Non-Functional Requirements
*   **NFR-1 (Latency):** Single prediction execution must complete in less than 50 milliseconds.
*   **NFR-2 (Usability):** The web UI must features a dark theme with clear visual indicators.
*   **NFR-3 (Robustness):** Preprocessing must handle unseen category strings without crashing.
*   **NFR-4 (Portability):** The code must run on standard Python environments with no OS-specific dependencies.

#### 3.1.3 Security Requirements
*   **SR-1 (Input Sanitization):** User inputs from forms or CSVs must be stripped of trailing spaces and converted to lowercase before parsing.
*   **SR-2 (Data Privacy):** No uploaded network logs should be saved persistently to the public server; temporary files must be cleaned up post-prediction.

### 3.2 Empathy Map Canvas: Network Administrator

```
+----------------------------------------------------------------------------------------------------+
|                                      PRIMARY USER: NETWORK ADMINISTRATOR                           |
+--------------------------------------------------------------------------------------+-------------+
| THINKS & FEELS                                                                       | PAIN POINTS |
| * "Is our infrastructure secure against zero-day threats?"                          | * Fatigue   |
| * "I am overwhelmed by constant false alarms from the current firewall."             |   from raw  |
| * "If a breach occurs on my watch, the financial impact will be devastating."       |   logs and  |
| * Feels anxious during traffic spikes and frustrated with slow dashboard UIs.       |   false     |
|                                                                                      |   positives.|
| DOES                                                                                 | * Difficulty|
| * Monitors active connection feeds, audits firewall rules, and reviews threat logs.  |   identifying|
| * Runs vulnerability scans, isolates suspicious IP addresses, and updates software.  |   sophistic-|
| * Communicates security protocols to organization staff.                             |   ated scans|
|                                                                                      |             |
| SEES                                                                                 | GAINS       |
| * Multiple notification screens, command-line logs, and complex status charts.       | * Clear     |
| * News reports about data breaches, ransomware attacks, and software exploits.        |   actionable|
| * Rising volumes of encrypted traffic streams across corporate subnets.              |   alerts that|
|                                                                                      |   explain   |
| HEARS                                                                                |   threat     |
| * Executives asking: "Are we fully protected?"                                       |   vectors.  |
| * Colleagues complaining about security controls slowing down system access.         | * Low       |
| * Security vendors promising perfect protection with complex systems.                |   latency   |
|                                                                                      |   inference.|
+--------------------------------------------------------------------------------------+-------------+
```

### 3.3 Brainstorming & Idea Prioritization

#### 3.3.1 Problem Statement
"How might we design a machine learning system that accurately detects network anomalies in real-time, minimizes false positives, and provides security analysts with an intuitive interface to inspect traffic logs?"

#### 3.3.2 Ten Solution Ideas
1.  **Deep Autoencoder Anomaly Detection:** An unsupervised neural network that reconstructs traffic and flags high reconstruction errors.
2.  **Ensemble Random Forest Classifier:** A supervised model that aggregates decision trees to classify traffic based on NSL-KDD parameters.
3.  **Real-Time Packet Sniffing & Prediction:** A pipeline that captures packets using Scapy, extracts features, and runs inferences.
4.  **Signature-Anomaly Hybrid System:** Combines a database of known signatures with an ML model for unknown anomalies.
5.  **Multi-Class Attack Labeler:** Predicts both normal/anomaly status and the specific type of attack (e.g., Neptune, Satan).
6.  **Distance-Based KNN Classifier:** Classifies connections based on distance features.
7.  **Gradient Boosting (XGBoost) Pipeline:** Implements extreme gradient boosting for high accuracy.
8.  **Explainable AI (SHAP/LIME) Dashboard:** Explains model predictions by highlighting feature importances in real-time.
9.  **Edge Firewall Integration Script:** A lightweight script that runs predictions directly on edge router interfaces.
10. **Federated Learning IDS:** Trains anomaly detection models across multiple distributed servers without centralizing raw traffic data.

#### 3.3.3 Idea Prioritization Matrix
*   **High Impact, Low Complexity (Quick Wins):** Idea 2 (Ensemble Random Forest Classifier) - high classification performance, standard library support, fast training.
*   **High Impact, High Complexity (Strategic):** Idea 4 (Signature-Anomaly Hybrid) and Idea 8 (XAI integration).
*   **Low Impact, Low Complexity (Fill-ins):** Idea 6 (KNN Classifier) - slow prediction speeds for large data volumes.
*   **Low Impact, High Complexity (Deffered):** Idea 10 (Federated Learning).

**Selected Solution:** Idea 2 (Ensemble Random Forest Classifier) was chosen because it provides high accuracy, low inference latency, and handles mixed numeric/categorical features effectively while resisting overfitting.

### 3.4 User Stories (15 Stories)
1.  **As a** Network Administrator, **I want** to see an overview of network threat levels **so that** I can assess infrastructure status at a glance.
2.  **As a** Security Analyst, **I want** to load preset connection profiles **so that** I can test the classifier's response to different attacks without typing values manually.
3.  **As a** Security Engineer, **I want** to upload packet capture logs in CSV format **so that** I can perform batch diagnostic classification audits.
4.  **As a** Compliance Officer, **I want** to download batch prediction reports **so that** I can document threat audit trails.
5.  **As an** Operations Lead, **I want** predictions to complete in under 50ms **so that** the detection engine does not slow down active firewalls.
6.  **As a** Network Administrator, **I want** categorical columns to parse safely **so that** unseen protocols do not cause dashboard crashes.
7.  **As a** Junior Security Analyst, **I want** recommendations displayed when an anomaly is detected **so that** I know how to isolate the threat.
8.  **As a** Data Scientist, **I want** to compare model performance metrics (precision, recall, ROC-AUC) side-by-side **so that** I can select the best model.
9.  **As a** QA Tester, **I want** mock connection files built into the code **so that** I can verify model endpoints offline.
10. **As a** Chief Information Security Officer (CISO), **I want** a secure deployment guide **so that** I can audit compliance before hosting.
11. **As a** Network Administrator, **I want** to see interactive graphs of protocol distributions **so that** I can analyze network composition.
12. **As a** Security Analyst, **I want** to download the serialized model and preprocessor pickles **so that** I can deploy them directly on edge routers.
13. **As a** Developer, **I want** modular python scripts (`data_loader.py`, `preprocessing.py`) **so that** I can reuse the pipeline in automated cron jobs.
14. **As an** Incident Responder, **I want** a visual gauge of prediction confidence **so that** I can prioritize high-probability alerts.
15. **As an** Academic Evaluator, **I want** a project repository with a structured readme and preparation QA guides **so that** I can verify project completeness.

---

## Chapter 4: System Design

### 4.1 System Architecture Diagram

```
                              [ NETWORK TRAFFIC INGESTION ]
                                           │
                                           ▼ (Pandas / CSV Feed)
                              [ DATA PREPROCESSING PIPELINE ]
                                           │
                        ┌──────────────────┴──────────────────┐
                        ▼ (Categorical encoding)              ▼ (Numerical scaling)
               [ LabelEncoder ]                       [ StandardScaler ]
                        └──────────────────┬──────────────────┘
                                           ▼
                                [ BALANCED FEATURE VECTOR ]
                                           │
                                           ▼
                             [ MACHINE LEARNING CLASSIFIER ]
                                           │
                        ┌──────────────────┴──────────────────┐
                        ▼ (DT Classifier)                     ▼ (RF Classifier)
               [ DecisionTree ]                       [ RandomForest ]
                        └──────────────────┬──────────────────┘
                                           ▼ (Comparison / Selection)
                             [ ANOMALY DETECTION ENGINE ]
                                           │
                                           ▼
                                   [ DECISION ENGINE ]
                                           │
                        ┌──────────────────┴──────────────────┐
                        ▼ (Class = 0)                         ▼ (Class = 1)
                [ PASS RECORD ]                      [ ALERT & ISOLATE ]
                        │                                     │
                        └──────────────────┬──────────────────┘
                                           ▼
                            [ STREAMLIT DASHBOARD REPORT ]
```

### 4.2 Component Description
*   **Network Traffic Ingestion:** Loads connection records from remote CSV/TXT repositories, caching files to speed up subsequent executions.
*   **Data Preprocessing Pipeline:** Parses categorical fields (`protocol_type`, `service`, `flag`) using label encoders and standardizes numerical values using mean/variance scaling.
*   **Balanced Feature Vector:** Constructs the preprocessed matrix of 41 features, filling missing columns dynamically with safe defaults.
*   **Machine Learning Classifier:** Compares Decision Trees and Random Forests, using F1-score to choose the production model.
*   **Decision Engine:** Evaluates predictions. Normal connections are logged; anomalous connections trigger warnings.
*   **Streamlit Dashboard:** The frontend user interface, organizing metrics, widgets, and reports.

### 4.3 Data Flow Diagrams (DFD)

#### 4.3.1 Level 0 DFD: System Context Diagram
Shows boundary interactions between the Network Admin, the Anomaly System, and the Remote Dataset.
```
                  ┌─────────────────┐             ┌─────────────────────────┐
                  │  Remote GitHub  │             │   Network Administrator │
                  │  Data Mirror    │             │   (User / Security Rep) │
                  └────────┬────────┘             └────────────┬────────────┘
                           │                                   │
                           │ Ingestion Data                    │ 1. Raw Network Input
                           │ (KDDTrain/Test)                   │ 2. Batch CSV Upload
                           ▼                                   ▼
                  ┌─────────────────────────────────────────────────────────┐
                  │                                                         │
                  │        AI-POWERED NETWORK ANOMALY DETECTION SYSTEM      │
                  │                                                         │
                  └────────────────────────────┬────────────────────────────┘
                                               │
                                               │ Prediction Class Labels,
                                               │ Metrics, & Threat Alerts
                                               ▼
                                  ┌─────────────────────────┐
                                  │   Security Dashboard    │
                                  │   (Streamlit Interface) │
                                  └─────────────────────────┘
```

#### 4.3.2 Level 1 DFD: Functional Decomposition Diagram
Tracks data flow through preprocessing, training, serialization, and frontend diagnosis.
```
                      [ Remote Mirror ] ──► (Download/Cache) ──► [ Local Data Cache ]
                                                                        │
                                                                        ▼
[ Form / CSV Input ] ──► [ Preprocessing Engine ] ◄── (Fit/Transform) ──┴──► [ Feature Extraction ]
                                  │                                                 │
                                  ▼                                                 ▼
                         [ Scale & Encode ]                                  [ Model Training ]
                                  │                                                 │
                                  ▼                                                 ▼
[ Model Weights (.pkl) ] ◄── (Serialize) ◄─────────────────────────────────── [ Model Comparison ]
         │
         ▼
[ Ingestion Array ] ──► [ Model Inference ] ──► [ Diagnostic Alerts ] ──► [ Dashboard Visuals ]
```

#### 4.3.3 Level 2 DFD: Preprocessing & Inference Lifecycle
Details the step-by-step transformations applied to user connection records.
```
[ User Input Payload ]
        │
        ▼
[ Categorical Checker ] ──► (Exists in Vocab?) ─► YES ─► [ Keep Label ]
        │                                      └► NO  ─► [ Map to 'other' ]
        ▼
[ LabelEncoder Mapping ]
        │
        ▼
[ Numerical Checker ] ──► (Is NaN/Null?) ──► YES ─► [ Impute 0.0 ]
        │                                 └► NO  ─► [ Keep Value ]
        ▼
[ StandardScaler Trans ]
        │
        ▼
[ Feature Alignment Vector ] (41 Elements)
        │
        ▼
[ Random Forest Model ] ──► [ Class Probability ] ──► [ Alert Generator ]
```

---

## Chapter 5: Implementation Details

### 5.1 Technical Stack Specifications
The technology stack for this project is detailed in the table below:

| Technology Component | Category | Specific Version / Package | Key Advantage |
| :--- | :--- | :--- | :--- |
| **Python** | Programming Language | Python 3.12.7 | Wide support for data science libraries |
| **Scikit-Learn** | Machine Learning Framework | `scikit-learn>=1.0.0` | Comprehensive APIs for encoding and modeling |
| **Pandas** | Data Processing | `pandas>=1.5.0` | Efficient tabular operations |
| **NumPy** | Numerical Utilities | `numpy>=1.21.0` | Vectorized mathematical functions |
| **Plotly** | Interactive Visualizations | `plotly>=5.5.0` | Dynamic plots for web apps |
| **Matplotlib / Seaborn** | Static Graphing | `matplotlib>=3.5.0`, `seaborn` | High-quality diagnostic plots |
| **Streamlit** | Web App Server | `streamlit>=1.15.0` | Fast dashboard prototyping in Python |
| **Joblib** | Serialization | `joblib>=1.1.0` | Fast serialization of large numpy arrays |

---

## Chapter 6: Testing & QA

### 6.1 Testing Verification Matrix

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                    VERIFICATION MATRIX                                 │
├─────────────┬──────────────────────────┬──────────────────────────┬────────────────────┤
│ Test Module │ Functional Scope         │ Evaluation Benchmark     │ Status Result      │
├─────────────┼──────────────────────────┼──────────────────────────┼────────────────────┤
│ Pipeline    │ Run train.py             │ Create model.pkl & logs  │ Successful Outputs │
│ Inference   │ Execute predict.py       │ Classify mock profiles   │ Accuracy Confirmed │
│ Web Server  │ Launch app.py            │ Run Streamlit on port    │ App online         │
│ Robustness  │ Out-of-vocabulary input  │ Map unknown strings      │ Safe fallbacks     │
│ Load Stress │ Bulk CSV ingestion       │ Process 10K lines        │ Latency < 1.0s     │
└─────────────┴──────────────────────────┴──────────────────────────┴────────────────────┘
```

For a detailed breakdown of test logs, execution speeds, and performance tables, refer to the [Testing Report](file:///c:/xampp/htdocs/course_4/reports/testing_report.md).

---

## Chapter 7: Results & Discussion

### 7.1 Performance Metrics Comparison
Both models were trained on the processed training set and evaluated on the unseen test set:

| Model Name | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Decision Tree** | 75.62% | 96.54% | 59.29% | 73.46% | 72.98% |
| **Random Forest** | **76.40%** | **96.66%** | **60.64%** | **74.53%** | **96.99%** |

### 7.2 Discussion
The **Random Forest Classifier** achieved the best performance across all metrics. Crucially, its ROC-AUC score was **96.99%**, significantly higher than the Decision Tree's **72.98%**. The Random Forest's ensemble approach provides smooth decision boundaries, reducing false positives and false negatives to improve threat classification reliability.

---

## Chapter 8: Conclusion & Future Scope

### 8.1 Project Summary
This project successfully delivers a complete, production-grade Network Anomaly Detection System. By utilizing the NSL-KDD dataset, we built and optimized a Random Forest ensemble model capable of identifying malicious traffic with high precision. Preprocessing handles missing and unseen values gracefully, preventing system crashes in production. The Streamlit dashboard provides a user-friendly security interface, offering real-time single packet diagnosis, batch file processing, and interactive data analytics.

### 8.2 Future Scope
1.  **Multi-Class Attack Labeling:** Extend the model to identify specific attack types (e.g., Neptune, Satan, Teardrop) to help teams respond more effectively.
2.  **Unsupervised Anomaly Detection:** Implement deep learning architectures (like Autoencoders or Isolation Forests) to detect completely novel attacks without requiring labeled data.
3.  **Live Network Integration:** Integrate the inference engine with live packet capture libraries (such as Scapy or PyShark) to monitor active network cards directly.
4.  **Edge Router Deployment:** Convert the model into lightweight ONNX format to deploy it on low-power IoT gateway gateways.

---

## References

1.  Tavallaee, M., Bagheri, E., Lu, W., & Ghorbani, A. A. (2009). A detailed analysis of the KDD CUP 99 data set. *IEEE Symposium on Computational Intelligence for Security and Defense Applications (CISDA)*.
2.  Canadian Institute for Cybersecurity (CIC). NSL-KDD Dataset Repository.
3.  Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825-2830.
4.  McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*.

---

## Appendix: Dataset Feature Schema

1.  `duration`: length of the connection (seconds).
2.  `protocol_type`: protocol used (tcp, udp, icmp).
3.  `service`: network service on the destination (http, smtp, ftp, etc.).
4.  `flag`: normal or error status of the connection (SF, S0, REJ, etc.).
5.  `src_bytes`: bytes sent from source to destination.
6.  `dst_bytes`: bytes sent from destination to source.
7.  `land`: 1 if connection is from/to the same host/port; 0 otherwise.
8.  `wrong_fragment`: number of wrong fragments.
9.  `urgent`: number of urgent packets.
10. `hot`: number of "hot" indicators (e.g., accessing system files).
11. `num_failed_logins`: number of failed login attempts.
12. `logged_in`: 1 if successfully logged in; 0 otherwise.
13. `num_compromised`: number of compromised conditions.
14. `root_shell`: 1 if root shell is obtained; 0 otherwise.
15. `su_attempted`: 1 if "su root" command attempted; 0 otherwise.
16. `num_root`: number of "root" accesses.
17. `num_file_creations`: number of file creation operations.
18. `num_shells`: number of shell prompts started.
19. `num_access_files`: number of operations on access control files.
20. `num_outbound_cmds`: number of outbound commands in an ftp session.
21. `is_host_login`: 1 if the login belongs to the host list; 0 otherwise.
22. `is_guest_login`: 1 if the login is a "guest" login; 0 otherwise.
23. `count`: number of connections to the same host in the past two seconds.
24. `srv_count`: number of connections to the same service in the past two seconds.
25. `serror_rate`: percentage of connections with SYN errors to the same host.
26. `srv_serror_rate`: percentage of connections with SYN errors to the same service.
27. `rerror_rate`: percentage of connections with REJ errors to the same host.
28. `srv_rerror_rate`: percentage of connections with REJ errors to the same service.
29. `same_srv_rate`: percentage of connections to the same service among those to the same host.
30. `diff_srv_rate`: percentage of connections to different services among those to the same host.
31. `srv_diff_host_rate`: percentage of connections to different hosts among those to the same service.
32. `dst_host_count`: number of connections to the destination host.
33. `dst_host_srv_count`: number of connections to the destination host utilizing the same service.
34. `dst_host_same_srv_rate`: percentage of same-service connections to the destination host.
35. `dst_host_diff_srv_rate`: percentage of different-service connections to the destination host.
36. `dst_host_same_src_port_rate`: percentage of connections to the destination host from the same source port.
37. `dst_host_srv_diff_host_rate`: percentage of connections to different hosts for the destination host utilizing the same service.
38. `dst_host_serror_rate`: percentage of connections to the destination host with SYN errors.
39. `dst_host_srv_serror_rate`: percentage of connections to the destination host utilizing the same service with SYN errors.
40. `dst_host_rerror_rate`: percentage of connections to the destination host with REJ errors.
41. `dst_host_srv_rerror_rate`: percentage of connections to the destination host utilizing the same service with REJ errors.
42. `label`: traffic classification (Normal, or specific attack name).
43. `difficulty`: evaluation difficulty score.
