import os
import urllib.request
import pandas as pd
import numpy as np

# Column names of the NSL-KDD dataset
COLUMNS = [
    'duration', 'protocol_type', 'service', 'flag', 'src_bytes',
    'dst_bytes', 'land', 'wrong_fragment', 'urgent', 'hot',
    'num_failed_logins', 'logged_in', 'num_compromised', 'root_shell',
    'su_attempted',
    'num_root', 'num_file_creations', 'num_shells', 'num_access_files',
    'num_outbound_cmds', 'is_host_login', 'is_guest_login', 'count',
    'srv_count', 'serror_rate', 'srv_serror_rate', 'rerror_rate',
    'srv_rerror_rate', 'same_srv_rate', 'diff_srv_rate',
    'srv_diff_host_rate', 'dst_host_count', 'dst_host_srv_count',
    'dst_host_same_srv_rate', 'dst_host_diff_srv_rate',
    'dst_host_same_src_port_rate', 'dst_host_srv_diff_host_rate',
    'dst_host_serror_rate', 'dst_host_srv_serror_rate',
    'dst_host_rerror_rate', 'dst_host_srv_rerror_rate', 'label',
    'difficulty'
]

# URLs to download the dataset
TRAIN_URL = "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTrain+.txt"
TEST_URL = "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTest+.txt"

def download_file(url, local_path):
    """
    Downloads a file from a URL and saves it to local_path.
    """
    print(f"Downloading {url} to {local_path}...")
    os.makedirs(os.path.dirname(local_path), exist_ok=True)
    try:
        urllib.request.urlretrieve(url, local_path)
        print("Download complete.")
        return True
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return False

def generate_synthetic_data(num_records=5000):
    """
    Generates synthetic but realistic network traffic data representing the NSL-KDD schema.
    This acts as a fallback for offline development.
    """
    print(f"Generating {num_records} synthetic network records representing the NSL-KDD schema...")
    np.random.seed(42)
    
    # Pre-define potential services and flags
    protocols = ['tcp', 'udp', 'icmp']
    services = ['http', 'private', 'domain', 'smtp', 'ftp_data', 'other', 'eco_i', 'ecr_i']
    flags = ['SF', 'S0', 'REJ', 'RSTR', 'RSTO', 'SH']
    
    # Common attacks in NSL-KDD
    attacks = ['neptune', 'warezclient', 'ipsweep', 'portsweep', 'teardrop', 'nmap', 'satan', 'smurf', 'pod', 'back']
    
    data = []
    for _ in range(num_records):
        is_normal = np.random.choice([True, False], p=[0.55, 0.45])
        
        # Determine attributes based on classification (Normal vs Anomaly)
        duration = 0 if not is_normal and np.random.rand() > 0.5 else int(np.random.exponential(10))
        protocol = np.random.choice(protocols, p=[0.7, 0.2, 0.1])
        
        if is_normal:
            service = np.random.choice(services, p=[0.6, 0.1, 0.1, 0.1, 0.05, 0.03, 0.01, 0.01])
            flag = 'SF' if np.random.rand() > 0.05 else np.random.choice(flags)
            src_bytes = int(np.random.normal(500, 200))
            dst_bytes = int(np.random.normal(2000, 1000))
            logged_in = 1 if service in ['http', 'smtp'] else 0
            count = int(np.random.exponential(5)) + 1
            serror_rate = 0.0 if np.random.rand() > 0.02 else np.random.rand()
            same_srv_rate = np.random.uniform(0.9, 1.0)
            diff_srv_rate = np.random.uniform(0.0, 0.1)
            dst_host_srv_count = int(np.random.normal(220, 30))
            label = 'normal'
        else:
            service = np.random.choice(services, p=[0.1, 0.4, 0.05, 0.02, 0.03, 0.2, 0.1, 0.1])
            flag = 'S0' if np.random.rand() > 0.4 else np.random.choice(flags)
            src_bytes = int(np.random.exponential(100)) if flag != 'SF' else int(np.random.exponential(15000))
            dst_bytes = int(np.random.exponential(50))
            logged_in = 0
            count = int(np.random.exponential(100)) + 10
            serror_rate = np.random.uniform(0.8, 1.0) if flag in ['S0', 'S1'] else np.random.uniform(0.0, 0.2)
            same_srv_rate = np.random.uniform(0.0, 0.3)
            diff_srv_rate = np.random.uniform(0.1, 1.0)
            dst_host_srv_count = int(np.random.exponential(10)) + 1
            label = np.random.choice(attacks)
            
        src_bytes = max(0, src_bytes)
        dst_bytes = max(0, dst_bytes)
        dst_host_srv_count = np.clip(dst_host_srv_count, 1, 255)
        
        record = {
            'duration': duration,
            'protocol_type': protocol,
            'service': service,
            'flag': flag,
            'src_bytes': src_bytes,
            'dst_bytes': dst_bytes,
            'land': 0 if np.random.rand() > 0.01 else 1,
            'wrong_fragment': 0 if np.random.rand() > 0.05 else int(np.random.choice([1, 3])),
            'urgent': 0,
            'hot': int(np.random.exponential(0.1)),
            'num_failed_logins': 0 if np.random.rand() > 0.01 else int(np.random.choice([1, 2])),
            'logged_in': logged_in,
            'num_compromised': 0,
            'su_attempted': 0,
            'num_root': 0,
            'num_file_creations': 0,
            'num_shells': 0,
            'num_access_files': 0,
            'num_outbound_cmds': 0,
            'is_host_login': 0,
            'is_guest_login': 0,
            'count': count,
            'srv_count': int(count * np.random.uniform(0.1, 1.0)),
            'serror_rate': serror_rate,
            'srv_serror_rate': serror_rate if np.random.rand() > 0.1 else np.random.rand(),
            'rerror_rate': 0.0 if serror_rate > 0.5 else np.random.uniform(0.0, 0.2),
            'srv_rerror_rate': 0.0 if serror_rate > 0.5 else np.random.uniform(0.0, 0.2),
            'same_srv_rate': same_srv_rate,
            'diff_srv_rate': diff_srv_rate,
            'srv_diff_host_rate': np.random.uniform(0.0, 0.2),
            'dst_host_count': int(np.random.uniform(10, 255)),
            'dst_host_srv_count': dst_host_srv_count,
            'dst_host_same_srv_rate': np.clip(dst_host_srv_count / 255.0, 0.0, 1.0),
            'dst_host_diff_srv_rate': np.random.uniform(0.0, 0.1) if is_normal else np.random.uniform(0.1, 0.8),
            'dst_host_same_src_port_rate': np.random.uniform(0.0, 0.2) if is_normal else np.random.uniform(0.2, 1.0),
            'dst_host_srv_diff_host_rate': np.random.uniform(0.0, 0.05),
            'dst_host_serror_rate': serror_rate,
            'dst_host_srv_serror_rate': serror_rate,
            'dst_host_rerror_rate': 0.0 if serror_rate > 0.5 else np.random.uniform(0.0, 0.2),
            'dst_host_srv_rerror_rate': 0.0 if serror_rate > 0.5 else np.random.uniform(0.0, 0.2),
            'label': label,
            'difficulty': int(np.random.uniform(10, 21))
        }
        data.append(record)
        
    return pd.DataFrame(data, columns=COLUMNS)

def get_dataset(data_dir="data"):
    """
    Retrieves the NSL-KDD dataset. It first attempts to load cached files.
    If cached files don't exist, it attempts to download them.
    If downloading fails, it generates a synthetic fallback.
    Returns:
        train_df, test_df
    """
    train_path = os.path.join(data_dir, "KDDTrain+.txt")
    test_path = os.path.join(data_dir, "KDDTest+.txt")
    
    # Check if local files exist
    train_exists = os.path.exists(train_path)
    test_exists = os.path.exists(test_path)
    
    if not (train_exists and test_exists):
        # Attempt to download
        download_train = download_file(TRAIN_URL, train_path)
        download_test = download_file(TEST_URL, test_path)
        
        if not (download_train and download_test):
            print("Failed to download NSL-KDD dataset files. Generating synthetic datasets as fallback.")
            train_df = generate_synthetic_data(num_records=5000)
            test_df = generate_synthetic_data(num_records=1500)
            
            # Save synthetic datasets locally to act as cache
            os.makedirs(data_dir, exist_ok=True)
            train_df.to_csv(train_path, index=False, header=False)
            test_df.to_csv(test_path, index=False, header=False)
            return train_df, test_df

    # Load from file
    print(f"Loading datasets from cache...")
    try:
        train_df = pd.read_csv(train_path, names=COLUMNS, header=None)
        test_df = pd.read_csv(test_path, names=COLUMNS, header=None)
    except Exception as e:
        print(f"Error reading dataset files: {e}. Re-generating synthetic dataset.")
        train_df = generate_synthetic_data(num_records=5000)
        test_df = generate_synthetic_data(num_records=1500)
        
    return train_df, test_df

if __name__ == "__main__":
    train, test = get_dataset()
    print(f"Train Shape: {train.shape}")
    print(f"Test Shape: {test.shape}")
    print(train.head(2))
