import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
import joblib

CATEGORICAL_COLS = ['protocol_type', 'service', 'flag']
NUMERICAL_COLS = [
    'duration', 'src_bytes', 'dst_bytes', 'land', 'wrong_fragment',
    'urgent', 'hot', 'num_failed_logins', 'logged_in', 'num_compromised',
    'root_shell', 'su_attempted', 'num_root', 'num_file_creations', 'num_shells',
    'num_access_files', 'num_outbound_cmds', 'is_host_login',
    'is_guest_login', 'count', 'srv_count', 'serror_rate',
    'srv_serror_rate', 'rerror_rate', 'srv_rerror_rate', 'same_srv_rate',
    'diff_srv_rate', 'srv_diff_host_rate', 'dst_host_count',
    'dst_host_srv_count', 'dst_host_same_srv_rate', 'dst_host_diff_srv_rate',
    'dst_host_same_src_port_rate', 'dst_host_srv_diff_host_rate',
    'dst_host_serror_rate', 'dst_host_srv_serror_rate',
    'dst_host_rerror_rate', 'dst_host_srv_rerror_rate'
]

class NetworkDataPreprocessor:
    def __init__(self):
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.fitted = False
        
        # Categorical lists to establish vocabulary and handle out-of-vocabulary values
        self.vocab = {
            'protocol_type': ['tcp', 'udp', 'icmp'],
            'flag': ['SF', 'S0', 'REJ', 'RSTR', 'RSTO', 'S1', 'SH', 'RSTOS0', 'S3', 'S2', 'OTH'],
            'service': [
                'http', 'private', 'domain', 'smtp', 'ftp_data', 'other', 'eco_i', 'ecr_i', 
                'telnet', 'finger', 'ftp', 'auth', 'pop_3', 'systat', 'uucp', 'imap4', 
                'pm_dump', 'rje', 'bgp', 'courier', 'uucp_path', 'iso_tsap', 'time', 
                'whois', 'vmnet', 'link', 'sunrpc', 'supdup', 'gopher', 'discard', 
                'name', 'domain_u', 'netbios_ns', 'netbios_dgm', 'netbios_ssn', 
                'echo', 'sql_net', 'daytime', 'pop_2', 'data_chunk', 'ldap', 'netstat', 
                'urh_i', 'X11', 'ctf', 'nntp', 'hostnames', 'exec', 'login', 'printer', 
                'klogin', 'kshell', 'shell', 'prof_mail', 'tar', 'efs', 'ssh', 
                'remote_job', 'red_node_t', 'irc', 'personal', 'csnet_ns', 'tftp_u', 
                'tim_i', 'pm_dump', 'red_node_t', 'harvest', 'shell', 'http_443', 
                'http_8001'
            ]
        }

    def _clean_categorical_values(self, df):
        """
        Ensures categorical columns only contain values present in self.vocab.
        Values outside of vocabulary are replaced with 'other'.
        """
        cleaned_df = df.copy()
        for col in CATEGORICAL_COLS:
            vocab_list = self.vocab[col]
            if col not in cleaned_df.columns:
                cleaned_df[col] = vocab_list[0]
            # Convert to string and strip
            cleaned_df[col] = cleaned_df[col].astype(str).str.strip().str.lower()
            
            # Map values not in vocab to 'other' if 'other' exists in vocab, else to the first element
            default_val = 'other' if 'other' in vocab_list else vocab_list[0]
            cleaned_df[col] = cleaned_df[col].apply(lambda x: x if x in vocab_list else default_val)
            
        return cleaned_df

    def fit(self, df):
        """
        Fits encoders and scalers on the training dataframe.
        """
        print("Fitting preprocessing pipelines...")
        df_clean = self._clean_categorical_values(df)
        
        # Ensure all numerical columns are present (fill missing with 0)
        for col in NUMERICAL_COLS:
            if col not in df_clean.columns:
                df_clean[col] = 0.0
                
        # Fit label encoders for categorical features
        for col in CATEGORICAL_COLS:
            le = LabelEncoder()
            # Force fitting on vocabulary list to ensure consistent encoding mappings
            le.fit(self.vocab[col])
            self.label_encoders[col] = le
            
        # Fit scaling on numerical features
        self.scaler.fit(df_clean[NUMERICAL_COLS])
        self.fitted = True
        return self

    def transform(self, df):
        """
        Transforms the dataframe using the fitted preprocessor.
        """
        if not self.fitted:
            raise ValueError("Preprocessor has not been fitted yet. Please run fit() first.")
            
        df_clean = self._clean_categorical_values(df)
        df_trans = df_clean.copy()
        
        # Apply label encoding
        for col in CATEGORICAL_COLS:
            le = self.label_encoders[col]
            df_trans[col] = le.transform(df_clean[col])
            
        # Ensure all numerical columns are present (fill missing with 0)
        for col in NUMERICAL_COLS:
            if col not in df_trans.columns:
                df_trans[col] = 0.0
                
        # Apply scaling
        df_trans[NUMERICAL_COLS] = self.scaler.transform(df_trans[NUMERICAL_COLS])
        
        # Binary target mapping: 'normal' is 0, any attack category is 1 (Anomaly)
        if 'label' in df_trans.columns:
            df_trans['target'] = df_trans['label'].apply(lambda x: 0 if str(x).strip().lower() == 'normal' else 1)
            
        return df_trans

    def fit_transform(self, df):
        self.fit(df)
        return self.transform(df)

    def extract_features_labels(self, df_transformed):
        """
        Splits preprocessed dataframe into feature matrix X and target vector y.
        """
        feature_cols = CATEGORICAL_COLS + NUMERICAL_COLS
        X = df_transformed[feature_cols]
        if 'target' in df_transformed.columns:
            y = df_transformed['target']
            return X, y
        return X, None

    def save(self, filepath):
        """
        Saves the preprocessor object to a pickle file.
        """
        dirname = os.path.dirname(filepath)
        if dirname:
            os.makedirs(dirname, exist_ok=True)
        joblib.dump(self, filepath)
        print(f"Preprocessor saved to {filepath}")

    @staticmethod
    def load(filepath):
        """
        Loads a preprocessor object from a pickle file.
        """
        print(f"Loading preprocessor from {filepath}...")
        return joblib.load(filepath)
