# AI-Powered Network Anomaly Detection System 🛡️🤖

[![Python Version](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/framework-Streamlit-red.svg)](https://streamlit.io/)
[![ML Framework](https://img.shields.io/badge/ML-Scikit--Learn-orange.svg)](https://scikit-learn.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

An end-to-end Machine Learning pipeline and interactive cybersecurity dashboard for real-time network traffic classification and intrusion detection using the **NSL-KDD dataset**.

---

## 📖 Project Overview

Modern enterprise network architectures are exposed to continuous, evolving threats. Signature-based firewalls fail to classify zero-day exploits or customized attack vectors. 

This repository implements a complete **Anomaly-based Network Intrusion Detection System (NIDS)**. By evaluating parameters from connection streams (duration, protocols, routing flags, packet volume, error rates), the system distinguishes between **Normal Traffic** and **Anomalous Traffic** (representing Denial of Service (DoS), Probing scans, Remote-to-Local (R2L), and User-to-Root (U2R) attacks).

We train and compare two primary classifiers:
1.  **Decision Tree Classifier**
2.  **Random Forest Ensemble Classifier**

The best-performing model is exported and exposed through a web dashboard for interactive, real-time single connection diagnostics and bulk traffic logs prediction.

---

## ✨ Features

*   📥 **Auto-Ingestion Pipeline:** Automatic downloading and caching of the NSL-KDD dataset, with a fallback synthetic data generator to enable immediate offline runs.
*   ⚙️ **Robust Preprocessor:** Custom label encoders with out-of-vocabulary fallback mapping, standardizing numeric columns defensively to handle missing fields.
*   🔍 **Single Connection Diagnoser:** Web form inputs with presets (e.g., normal HTTP traffic, SYN Flood DoS, Port Sweep Probe) for quick evaluations.
*   📁 **Batch Log Processor:** Upload a CSV packet capture log, run predictions on thousands of rows, and download diagnosed threat logs.
*   📊 **Security Analytics Dashboard:** Interactive Plotly charts showing protocol distributions, correlation matrices, and model comparison gauges.
*   📄 **Academic Reports Portal:** Built-in portal to view the academic report abstract, technology table, and download serialized model pickles directly.

---

## 🛠️ Technology Stack

*   **Programming Language:** Python 3.12
*   **Machine Learning:** Scikit-Learn
*   **Data Science:** Pandas, NumPy
*   **Visualizations:** Plotly, Matplotlib, Seaborn
*   **Interface:** Streamlit
*   **Serialization:** Joblib

---

## 📦 Directory Structure

```
Network-Anomaly-Detection/
├── data/                       # Cached dataset files (KDDTrain+, KDDTest+)
├── models/                     # Serialized preprocessors and classifiers
│   ├── preprocessor.pkl
│   ├── decision_tree.pkl
│   └── random_forest.pkl
├── reports/                    # Diagnostic plots, JSON metrics, and reports
│   ├── confusion_matrix_*.png
│   ├── feature_importance_*.png
│   ├── decision_tree_metrics.json
│   ├── random_forest_metrics.json
│   ├── project_report.md       # Full academic report (Chapters 1-8)
│   ├── interview_prep.md       # 30 Tech QA & 25 Viva QA
│   ├── resume_content.md       # Ready resume statements
│   └── testing_report.md       # Functional/Load test records
├── src/                        # Pipeline source code modules
│   ├── data_loader.py          # Data ingestion and synthetic generator
│   ├── preprocessing.py        # Robust encoders and standard scalers
│   └── models.py               # Classifier definition & metric evaluations
├── app.py                      # Multi-page Streamlit web application
├── train.py                    # Training orchestrator script
├── predict.py                  # CLI single/batch inference utility
├── requirements.txt            # Package dependencies
└── model.pkl                   # Production model file (Random Forest)
```

---

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/network-anomaly-detection.git
cd network-anomaly-detection
```

### 2. Configure Virtual Environment (Optional but recommended)
```bash
python -m venv venv
venv\Scripts\activate      # On Windows
source venv/bin/activate    # On macOS/Linux
```

### 3. Install Dependencies
```bash
python -m pip install -r requirements.txt
```

---

## 💻 Usage Instructions

### 1. Run the Training Pipeline
Triggers dataset loading, fits the preprocessing parameters, trains both classifiers, saves evaluation plots, and exports the production weights:
```bash
python train.py
```

### 2. Run CLI Predictions
Test predictions directly from your terminal using mock profiles:
```bash
python predict.py --run-test
```

Or run prediction on a custom JSON payload:
```bash
python predict.py --json "{\"duration\":0,\"protocol_type\":\"tcp\",\"service\":\"http\",\"flag\":\"SF\",\"src_bytes\":340,\"dst_bytes\":1480,\"count\":2,\"srv_count\":2,\"serror_rate\":0.0}"
```

Or run batch predictions on a raw CSV file and write results to a file:
```bash
python predict.py --csv path/to/logs.csv --out path/to/results.csv
```

### 3. Launch the Streamlit Dashboard
Launch the interactive web application:
```bash
streamlit run app.py
```
Open your web browser and navigate to `http://localhost:8501`.

---

## 📊 Experimental Results

| Classifier Model | Test Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Decision Tree** | 75.62% | 96.54% | 59.29% | 73.46% | 72.98% |
| **Random Forest** | **76.40%** | **96.66%** | **60.64%** | **74.53%** | **96.99%** |

The **Random Forest** model was selected for production due to its high F1-Score (74.53%) and superior ROC-AUC score (96.99%), ensuring reliable anomaly boundaries and minimizing missed security breaches.

---

## 🔮 Future Improvements

1.  **Multi-Class Labeling:** Upgrade the classification layers to identify specific attack types (e.g., Neptune, Satan) for specialized incident response.
2.  **Unsupervised Anomaly Detection:** Implement autoencoder networks to capture novel attacks without requiring historical labels.
3.  **Live Capture Auditing:** Integrate the pipeline with Scapy to sniff and classify live network packet captures.
4.  **Edge Integration:** Port the serialized pipeline to ONNX for low-latency firewalls.
