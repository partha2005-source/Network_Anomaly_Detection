import os
import sys
import json
import argparse
import pandas as pd
import numpy as np
import joblib

from src.preprocessing import NetworkDataPreprocessor, CATEGORICAL_COLS, NUMERICAL_COLS

def predict_single(data_dict, model_path="model.pkl", preprocessor_path="models/preprocessor.pkl"):
    """
    Predicts classification for a single network record.
    """
    if not os.path.exists(model_path) or not os.path.exists(preprocessor_path):
        raise FileNotFoundError("Model or preprocessor artifacts not found. Please run train.py first.")
        
    model = joblib.load(model_path)
    preprocessor = NetworkDataPreprocessor.load(preprocessor_path)
    
    # Load input into DataFrame
    df = pd.DataFrame([data_dict])
    
    # Preprocess
    df_transformed = preprocessor.transform(df)
    X, _ = preprocessor.extract_features_labels(df_transformed)
    
    # Predict
    pred = model.predict(X)[0]
    
    # Get probabilities
    if hasattr(model, "predict_proba"):
        prob = model.predict_proba(X)[0][pred]
    else:
        prob = 1.0
        
    label_map = {0: "Normal Traffic", 1: "Anomalous Traffic"}
    return {
        "prediction_code": int(pred),
        "prediction_label": label_map[pred],
        "confidence": float(prob)
    }

def predict_batch(csv_path, output_path=None, model_path="model.pkl", preprocessor_path="models/preprocessor.pkl"):
    """
    Predicts classifications for a batch of network records from a CSV file.
    """
    if not os.path.exists(model_path) or not os.path.exists(preprocessor_path):
        raise FileNotFoundError("Model or preprocessor artifacts not found. Please run train.py first.")
        
    model = joblib.load(model_path)
    preprocessor = NetworkDataPreprocessor.load(preprocessor_path)
    
    df = pd.read_csv(csv_path)
    
    # Transform
    df_transformed = preprocessor.transform(df)
    X, _ = preprocessor.extract_features_labels(df_transformed)
    
    # Predict
    preds = model.predict(X)
    
    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(X)[:, 1]
    else:
        probs = preds.astype(float)
        
    df['prediction_code'] = preds
    df['prediction_label'] = df['prediction_code'].map({0: "Normal Traffic", 1: "Anomalous Traffic"})
    df['anomaly_probability'] = probs
    
    if output_path:
        df.to_csv(output_path, index=False)
        print(f"Batch predictions saved to {output_path}")
        
    return df

def get_mock_normal():
    return {
        'duration': 0, 'protocol_type': 'tcp', 'service': 'http', 'flag': 'SF', 'src_bytes': 340,
        'dst_bytes': 1480, 'land': 0, 'wrong_fragment': 0, 'urgent': 0, 'hot': 0,
        'num_failed_logins': 0, 'logged_in': 1, 'num_compromised': 0, 'su_attempted': 0,
        'num_root': 0, 'num_file_creations': 0, 'num_shells': 0, 'num_access_files': 0,
        'num_outbound_cmds': 0, 'is_host_login': 0, 'is_guest_login': 0, 'count': 2,
        'srv_count': 2, 'serror_rate': 0.0, 'srv_serror_rate': 0.0, 'rerror_rate': 0.0,
        'srv_rerror_rate': 0.0, 'same_srv_rate': 1.0, 'diff_srv_rate': 0.0,
        'srv_diff_host_rate': 0.0, 'dst_host_count': 150, 'dst_host_srv_count': 255,
        'dst_host_same_srv_rate': 1.0, 'dst_host_diff_srv_rate': 0.0,
        'dst_host_same_src_port_rate': 0.01, 'dst_host_srv_diff_host_rate': 0.04,
        'dst_host_serror_rate': 0.0, 'dst_host_srv_serror_rate': 0.0,
        'dst_host_rerror_rate': 0.0, 'dst_host_srv_rerror_rate': 0.0
    }

def get_mock_anomalous():
    return {
        'duration': 0, 'protocol_type': 'tcp', 'service': 'private', 'flag': 'S0', 'src_bytes': 0,
        'dst_bytes': 0, 'land': 0, 'wrong_fragment': 0, 'urgent': 0, 'hot': 0,
        'num_failed_logins': 0, 'logged_in': 0, 'num_compromised': 0, 'su_attempted': 0,
        'num_root': 0, 'num_file_creations': 0, 'num_shells': 0, 'num_access_files': 0,
        'num_outbound_cmds': 0, 'is_host_login': 0, 'is_guest_login': 0, 'count': 240,
        'srv_count': 12, 'serror_rate': 1.0, 'srv_serror_rate': 1.0, 'rerror_rate': 0.0,
        'srv_rerror_rate': 0.0, 'same_srv_rate': 0.05, 'diff_srv_rate': 0.07,
        'srv_diff_host_rate': 0.0, 'dst_host_count': 255, 'dst_host_srv_count': 12,
        'dst_host_same_srv_rate': 0.05, 'dst_host_diff_srv_rate': 0.07,
        'dst_host_same_src_port_rate': 0.0, 'dst_host_srv_diff_host_rate': 0.0,
        'dst_host_serror_rate': 1.0, 'dst_host_srv_serror_rate': 1.0,
        'dst_host_rerror_rate': 0.0, 'dst_host_srv_rerror_rate': 0.0
    }

def main():
    parser = argparse.ArgumentParser(description="Run predictions with trained Network Anomaly Detection models.")
    parser.add_argument("--json", type=str, help="JSON string of feature key-values for single prediction.")
    parser.add_argument("--csv", type=str, help="Path to input CSV file for batch prediction.")
    parser.add_argument("--out", type=str, help="Path to write batch predictions output CSV file.")
    parser.add_argument("--model", type=str, default="model.pkl", help="Path to classification model file.")
    parser.add_argument("--preprocessor", type=str, default="models/preprocessor.pkl", help="Path to scaler/encoder file.")
    parser.add_argument("--run-test", action="store_true", help="Run a verification test using mock data.")
    
    args = parser.parse_args()
    
    # If test mode is requested or no args are supplied, run a demonstration
    if args.run_test or (not args.json and not args.csv):
        print("Running verification test on mock normal & anomalous network connection profiles...")
        try:
            normal_sample = get_mock_normal()
            anom_sample = get_mock_anomalous()
            
            res_normal = predict_single(normal_sample, args.model, args.preprocessor)
            res_anom = predict_single(anom_sample, args.model, args.preprocessor)
            
            print("\n" + "=" * 50)
            print("MOCK PROFILE 1: HTTP Regular Traffic (SF Flag)")
            print("=" * 50)
            print(json.dumps(res_normal, indent=4))
            
            print("\n" + "=" * 50)
            print("MOCK PROFILE 2: Denial of Service Syn Flood (S0 Flag)")
            print("=" * 50)
            print(json.dumps(res_anom, indent=4))
            print("=" * 50)
        except Exception as e:
            print(f"Error executing predictions: {e}")
            print("Please ensure you have run 'python train.py' to generate model.pkl and models/preprocessor.pkl.")
            sys.exit(1)
            
    elif args.json:
        try:
            data = json.loads(args.json)
            result = predict_single(data, args.model, args.preprocessor)
            print(json.dumps(result, indent=4))
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)
            
    elif args.csv:
        try:
            predict_batch(args.csv, args.out, args.model, args.preprocessor)
        except Exception as e:
            print(f"Error in batch processing: {e}")
            sys.exit(1)

if __name__ == "__main__":
    main()
