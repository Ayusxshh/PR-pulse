# PR Pulse 🚀

PR Pulse is an end-to-end data collection, data cleaning, and machine learning pipeline that collects pull request (PR) metrics from popular open-source repositories using the GitHub GraphQL API, processes and cleans the data, and builds predictive models.

---

## 📂 Project Structure

```text
PR-pulse/
├── collect_prs.py        # Script to fetch PR metadata from GitHub GraphQL API
├── data_cleaning.ipynb   # Jupyter Notebook for cleaning and feature engineering
├── model_training.ipynb  # Jupyter Notebook for training ML models
├── test_auth.py          # Quick test script to verify GitHub API authentication
├── requirements.txt      # Python dependencies
├── .env.example          # Template for environment variables
└── data/                 # Data directory (raw & processed datasets)
```

---

## ⚙️ Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/PR-pulse.git
   cd PR-pulse
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your GitHub Token:**
   - Create a personal access token on GitHub (`Settings -> Developer settings -> Personal access tokens`).
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Open `.env` and add your token:
     ```env
     GITHUB_TOKEN=your_actual_github_token_here
     ```

---

## 🚀 Usage Guide

### 1. Test Authentication
Verify your GitHub token works correctly by running:
```bash
python test_auth.py
```

### 2. Collect Pull Request Data
Run the collection script to pull PR metadata (such as additions, deletions, changed files, closure times, etc.) from target repositories (FastAPI, Pandas, Scikit-Learn, Matplotlib) into `data/raw/`:
```bash
python collect_prs.py
```

### 3. Clean and Process Data
Open and run `data_cleaning.ipynb` to clean raw datasets, handle missing values, and prepare features for modeling.

### 4. Train Models
Open and run `model_training.ipynb` to train machine learning models and evaluate performance.

---

## 📝 License
This project is open-source and available under the [MIT License](LICENSE).
