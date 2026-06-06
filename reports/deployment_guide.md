# Deployment Guide: AI-Powered Network Anomaly Detection System

This document outlines the step-by-step instructions to commit, push, publish, and host the Network Anomaly Detection application on standard industrial hosting platforms.

---

## 1. Version Control & GitHub Repository Setup

### Step 1.1: Initialize Git Local Repository
Open a terminal in the project root directory and initialize version control:
```bash
git init
```

### Step 1.2: Configure `.gitignore`
To prevent large raw datasets, temporary cache files, and virtual environments from cluttering the remote repository, create a `.gitignore` file:
```bash
# Virtual environments
venv/
.venv/
env/

# Python caching
__pycache__/
*.pyc

# Local Data Cache (if you wish to exclude raw datasets)
data/temp_batch_*.csv

# Model pickles (Optional: you can track production model.pkl but exclude training logs/sub-models if desired)
models/decision_tree.pkl
models/random_forest.pkl
```

### Step 1.3: Stage and Commit Files
Add all modules, dashboards, requirements, and markdown reports to the staging area:
```bash
git add .
git commit -m "Initial commit: AI-Powered Network Anomaly Detection System complete"
```

### Step 1.4: Push to GitHub
Create a new blank repository on GitHub, then link it to your local environment and push your branch:
```bash
git remote add origin https://github.com/your-username/network-anomaly-detection.git
git branch -M main
git push -u origin main
```

---

## 2. Deploying to Streamlit Cloud (Free Web Dashboard Hosting)

Streamlit Cloud pulls source code directly from a GitHub repository, installs dependencies from `requirements.txt`, and runs the application server.

### Step 2.1: Log in to Streamlit Share
1.  Navigate to [Streamlit Community Cloud](https://share.streamlit.io/).
2.  Click **"Sign in with GitHub"** and authorize the connection.

### Step 2.2: Configure Deployment Details
1.  Click the **"New app"** button.
2.  Select your repository: `your-username/network-anomaly-detection`.
3.  Select the branch: `main`.
4.  Specify the main file path: `app.py`.
5.  Click **"Deploy!"**.

### Step 2.3: Auditing Application Logs
Streamlit will install requirements and launch the web server. You can check progress by expanding the **"Manage app"** panel in the bottom right corner to view setup logs. The app will be available at a public URL (e.g., `https://your-app-name.streamlit.app/`).

---

## 3. Deploying to Render (REST API or Docker Container Deployment)

For production systems, exposing the model via a REST API (using FastAPI or Flask) hosted on a cloud engine is standard practice.

### Step 3.1: Log in to Render
1.  Go to [Render](https://render.com/).
2.  Sign in using your GitHub account.

### Step 3.2: Create a Web Service
1.  On the Render dashboard, click **"New +"** and select **"Web Service"**.
2.  Connect your GitHub repository `your-username/network-anomaly-detection`.
3.  Configure application settings:
    *   **Name:** `network-anomaly-detector`
    *   **Environment:** `Python`
    *   **Region:** Select the region closest to your users (e.g., Oregon, Frankfurt).
    *   **Branch:** `main`
    *   **Build Command:** `pip install -r requirements.txt && python train.py` (this guarantees the model is trained and cached before launching the web server).
    *   **Start Command:** `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
    *   **Instance Type:** Select the **Free** tier.
4.  Click **"Create Web Service"**.

Render will deploy the service and map a custom URL (e.g., `https://network-anomaly-detector.onrender.com`).
