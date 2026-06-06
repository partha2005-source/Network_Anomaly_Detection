import os
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from src.data_loader import get_dataset
from src.preprocessing import NetworkDataPreprocessor
from src.models import (
    train_decision_tree, train_random_forest,
    evaluate_model, save_model
)

def plot_confusion_matrix(cm, title, filepath):
    """
    Saves a styled confusion matrix plot.
    """
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False,
                xticklabels=['Normal', 'Anomalous'],
                yticklabels=['Normal', 'Anomalous'])
    plt.title(f'Confusion Matrix - {title}', fontsize=14, pad=15)
    plt.ylabel('True Class', fontsize=12)
    plt.xlabel('Predicted Class', fontsize=12)
    plt.tight_layout()
    plt.savefig(filepath, dpi=150)
    plt.close()

def plot_feature_importance(model, feature_names, title, filepath):
    """
    Saves a styled top 15 feature importance plot.
    """
    importances = model.feature_importances_
    indices = np.argsort(importances)[::-1]
    
    top_n = min(15, len(feature_names))
    top_indices = indices[:top_n]
    top_features = [feature_names[i] for i in top_indices]
    top_importances = importances[top_indices]
    
    plt.figure(figsize=(10, 6))
    sns.barplot(x=top_importances, y=top_features, palette='viridis')
    plt.title(f'Top {top_n} Feature Importances - {title}', fontsize=14, pad=15)
    plt.xlabel('Relative Importance', fontsize=12)
    plt.ylabel('Feature Name', fontsize=12)
    plt.tight_layout()
    plt.savefig(filepath, dpi=150)
    plt.close()

def run_pipeline():
    print("=" * 60)
    print("AI-POWERED NETWORK ANOMALY DETECTION TRAINING PIPELINE")
    print("=" * 60)
    
    # 1. Load Data
    train_raw, test_raw = get_dataset()
    
    # Create directories for outputs
    os.makedirs("models", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    
    # 2. Preprocess Data
    preprocessor = NetworkDataPreprocessor()
    train_processed = preprocessor.fit_transform(train_raw)
    test_processed = preprocessor.transform(test_raw)
    
    X_train, y_train = preprocessor.extract_features_labels(train_processed)
    X_test, y_test = preprocessor.extract_features_labels(test_processed)
    
    # Save Preprocessor state
    preprocessor.save("models/preprocessor.pkl")
    
    feature_names = list(X_train.columns)
    
    # 3. Train Models
    dt_model = train_decision_tree(X_train, y_train, max_depth=10, random_state=42)
    rf_model = train_random_forest(X_train, y_train, n_estimators=100, max_depth=12, random_state=42)
    
    # 4. Evaluate Models
    print("\nEvaluating Decision Tree Classifier...")
    dt_metrics = evaluate_model(dt_model, X_test, y_test)
    
    print("Evaluating Random Forest Classifier...")
    rf_metrics = evaluate_model(rf_model, X_test, y_test)
    
    # Print metrics comparison
    print("\n" + "=" * 60)
    print("MODEL COMPARISON SUMMARY")
    print("=" * 60)
    print(f"{'Metric':<20} | {'Decision Tree':<15} | {'Random Forest':<15}")
    print("-" * 60)
    for m in ['accuracy', 'precision', 'recall', 'f1_score', 'roc_auc']:
        print(f"{m.capitalize():<20} | {dt_metrics[m]:.6f}      | {rf_metrics[m]:.6f}")
    print("=" * 60)
    
    # 5. Save Plots and Logs
    print("\nGenerating evaluation plots...")
    plot_confusion_matrix(dt_metrics['confusion_matrix'], "Decision Tree", "reports/confusion_matrix_dt.png")
    plot_confusion_matrix(rf_metrics['confusion_matrix'], "Random Forest", "reports/confusion_matrix_rf.png")
    
    plot_feature_importance(dt_model, feature_names, "Decision Tree", "reports/feature_importance_dt.png")
    plot_feature_importance(rf_model, feature_names, "Random Forest", "reports/feature_importance_rf.png")
    
    # Save metrics JSONs (numpy types converted to float/lists for serialization)
    dt_serializable = {
        'accuracy': float(dt_metrics['accuracy']),
        'precision': float(dt_metrics['precision']),
        'recall': float(dt_metrics['recall']),
        'f1_score': float(dt_metrics['f1_score']),
        'roc_auc': float(dt_metrics['roc_auc']),
        'confusion_matrix': dt_metrics['confusion_matrix'].tolist(),
        'classification_report': dt_metrics['classification_report_dict']
    }
    
    rf_serializable = {
        'accuracy': float(rf_metrics['accuracy']),
        'precision': float(rf_metrics['precision']),
        'recall': float(rf_metrics['recall']),
        'f1_score': float(rf_metrics['f1_score']),
        'roc_auc': float(rf_metrics['roc_auc']),
        'confusion_matrix': rf_metrics['confusion_matrix'].tolist(),
        'classification_report': rf_metrics['classification_report_dict']
    }
    
    with open("reports/decision_tree_metrics.json", "w") as f:
        json.dump(dt_serializable, f, indent=4)
        
    with open("reports/random_forest_metrics.json", "w") as f:
        json.dump(rf_serializable, f, indent=4)
        
    # Save model files
    save_model(dt_model, "models/decision_tree.pkl")
    save_model(rf_model, "models/random_forest.pkl")
    
    # 6. Select and Save Best Model
    # Choose best based on F1-Score
    best_model_name = "Random Forest" if rf_metrics['f1_score'] >= dt_metrics['f1_score'] else "Decision Tree"
    best_model = rf_model if best_model_name == "Random Forest" else dt_model
    
    print(f"\nRecommended Model based on F1-Score: {best_model_name}")
    save_model(best_model, "model.pkl")
    print("Production model exported to root directory as model.pkl")
    print("=" * 60)

if __name__ == "__main__":
    run_pipeline()
