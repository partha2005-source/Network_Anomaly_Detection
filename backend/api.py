import os
import sys
import json
import time
import pandas as pd
import numpy as np
from flask import Flask, request, jsonify

# Add backend directory to sys.path so we can import src modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.preprocessing import NetworkDataPreprocessor
from src.models import load_model

app = Flask(__name__)

# Base directory configurations
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) # course_4/backend
ROOT_DIR = os.path.dirname(BASE_DIR)                  # course_4

MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
PREPROCESSOR_PATH = os.path.join(ROOT_DIR, "models", "preprocessor.pkl")

# Global variables for caching model/preprocessor
model = None
preprocessor = None
system_start_time = time.time()

def load_resources():
    global model, preprocessor
    try:
        if os.path.exists(MODEL_PATH):
            model = load_model(MODEL_PATH)
        if os.path.exists(PREPROCESSOR_PATH):
            preprocessor = NetworkDataPreprocessor.load(PREPROCESSOR_PATH)
    except Exception as e:
        print(f"Error loading model resources: {e}")

# Load model weights on startup
load_resources()

# Simple CORS headers handler to allow frontend Fetch API calls
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

@app.route("/status", methods=["GET"])
def get_status():
    """
    Returns diagnostic details about the running service.
    """
    uptime = time.time() - system_start_time
    model_loaded = (model is not None) and (preprocessor is not None)
    
    return jsonify({
        "status": "online" if model_loaded else "degraded",
        "system": "AnomalyDetect AI Ingestion Server",
        "uptime_seconds": int(uptime),
        "engine_active": model_loaded,
        "active_model_file": os.path.basename(MODEL_PATH) if os.path.exists(MODEL_PATH) else "None",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    })

@app.route("/model-info", methods=["GET"])
def get_model_info():
    """
    Returns schema list and metadata about the classifier.
    """
    if preprocessor is None:
        return jsonify({"error": "Preprocessor not loaded. Run train.py first."}), 503
        
    return jsonify({
        "dataset_name": "NSL-KDD Benchmarks",
        "features_count": len(preprocessor.vocab['protocol_type']) + len(preprocessor.vocab['flag']) + len(preprocessor.vocab['service']) + len(preprocessor.vocab.keys()), # conceptual count
        "protocol_options": preprocessor.vocab['protocol_type'],
        "flag_options": preprocessor.vocab['flag'],
        "service_options": preprocessor.vocab['service'][:15], # top 15 shown
        "active_threshold": 0.5
    })

@app.route("/performance", methods=["GET"])
def get_performance():
    """
    Exposes metrics comparison logs generated during training.
    """
    metrics_path_rf = os.path.join(ROOT_DIR, "reports", "random_forest_metrics.json")
    metrics_path_dt = os.path.join(ROOT_DIR, "reports", "decision_tree_metrics.json")
    
    performance_data = {}
    try:
        if os.path.exists(metrics_path_rf):
            with open(metrics_path_rf, "r") as f:
                performance_data["random_forest"] = json.load(f)
        if os.path.exists(metrics_path_dt):
            with open(metrics_path_dt, "r") as f:
                performance_data["decision_tree"] = json.load(f)
                
        if not performance_data:
            return jsonify({"error": "Performance metrics files not found. Run train.py first."}), 404
            
        return jsonify(performance_data)
    except Exception as e:
        return jsonify({"error": f"Failed to retrieve performance: {str(e)}"}), 500

@app.route("/predict", methods=["POST", "OPTIONS"])
def predict():
    """
    Ingests connection parameters, preprocesses, and outputs risk prediction.
    """
    if request.method == "OPTIONS":
        return jsonify({"status": "ok"}), 200
        
    global model, preprocessor
    if model is None or preprocessor is None:
        # Attempt to reload resources in case they were generated post-startup
        load_resources()
        if model is None or preprocessor is None:
            return jsonify({"error": "Inference resources not available. Ensure models are trained."}), 503
            
    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"error": "Empty input JSON payload"}), 400
            
        # In live deployments, input might have fewer parameters. Our preprocessor 
        # has defensive fallbacks to dynamically fill missing values with 0/defaults.
        df = pd.DataFrame([data])
        
        # Transform using preprocessor
        df_trans = preprocessor.transform(df)
        X, _ = preprocessor.extract_features_labels(df_trans)
        
        # Run inference
        pred = int(model.predict(X)[0])
        
        # Get probability
        if hasattr(model, "predict_proba"):
            prob = float(model.predict_proba(X)[0][pred])
        else:
            prob = 1.0
            
        label_map = {0: "Normal Traffic", 1: "Anomalous Traffic"}
        
        return jsonify({
            "status": "success",
            "prediction_code": pred,
            "prediction_label": label_map[pred],
            "probability": prob,
            "threat_level": "CRITICAL" if pred == 1 else "SAFE",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })
        
    except Exception as e:
        return jsonify({"error": f"Error running inference: {str(e)}"}), 500

if __name__ == "__main__":
    load_resources()
    # Run Flask local development server
    app.run(host="127.0.0.1", port=5000, debug=True)
