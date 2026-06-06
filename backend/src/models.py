import os
import joblib
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)

def train_decision_tree(X_train, y_train, max_depth=10, random_state=42):
    """
    Trains and returns a Decision Tree Classifier.
    """
    print(f"Training Decision Tree Classifier (max_depth={max_depth})...")
    model = DecisionTreeClassifier(max_depth=max_depth, random_state=random_state)
    model.fit(X_train, y_train)
    return model

def train_random_forest(X_train, y_train, n_estimators=100, max_depth=12, random_state=42):
    """
    Trains and returns a Random Forest Classifier.
    """
    print(f"Training Random Forest Classifier (n_estimators={n_estimators}, max_depth={max_depth})...")
    model = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth, random_state=random_state, n_jobs=-1)
    model.fit(X_train, y_train)
    return model

def evaluate_model(model, X_test, y_test):
    """
    Evaluates a model and returns a dictionary of metrics.
    """
    y_pred = model.predict(X_test)
    
    # Check if the model has predict_proba
    if hasattr(model, "predict_proba"):
        y_prob = model.predict_proba(X_test)[:, 1]
    else:
        y_prob = y_pred
        
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    
    try:
        auc = roc_auc_score(y_test, y_prob)
    except Exception:
        auc = 0.5
        
    cm = confusion_matrix(y_test, y_pred)
    class_report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)
    class_report_txt = classification_report(y_test, y_pred, zero_division=0)
    
    metrics = {
        'accuracy': acc,
        'precision': prec,
        'recall': rec,
        'f1_score': f1,
        'roc_auc': auc,
        'confusion_matrix': cm,
        'classification_report_dict': class_report,
        'classification_report_text': class_report_txt
    }
    return metrics

def save_model(model, filepath):
    """
    Saves a trained model to a joblib file.
    """
    dirname = os.path.dirname(filepath)
    if dirname:
        os.makedirs(dirname, exist_ok=True)
    joblib.dump(model, filepath)
    print(f"Model saved to {filepath}")

def load_model(filepath):
    """
    Loads a model from a joblib file.
    """
    print(f"Loading model from {filepath}...")
    return joblib.load(filepath)
