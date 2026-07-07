# 🏥 AI-Based Diabetes Risk Prediction System

> **EASTC Bachelor of Data Science — Year III Research Project (2025/2026)**  
> Supervisor: Dr. Bernada Sianga

A full-stack, production-ready machine learning web application for predicting diabetes risk levels (High / Medium / Low) among adult patients using demographic, lifestyle, and clinical data.

---

## 📋 Table of Contents

1. [Project Overview](#overview)
2. [Technology Stack](#tech-stack)
3. [Project Structure](#structure)
4. [Installation & Setup](#setup)
5. [Running the Application](#running)
6. [System Pages](#pages)
7. [Machine Learning Pipeline](#ml)
8. [Database Schema](#database)
9. [API Endpoints](#api)
10. [Docker Deployment](#docker)
11. [Team Members](#team)

---

## 🔍 Project Overview <a name="overview"></a>

This system addresses the critical challenge of **late diabetes diagnosis** in healthcare settings. Using supervised machine learning (Logistic Regression, Random Forest, XGBoost), the platform:

- Predicts diabetes risk levels (High / Medium / Low) in real time
- Stores patient history and tracks health trends over time
- Provides SHAP-based explainability for clinical trust
- Enables direct doctor communication via WhatsApp and email
- Generates downloadable PDF risk reports
- Includes an admin analytics dashboard for population-level insights

---

## 🛠 Technology Stack <a name="tech-stack"></a>

| Layer          | Technology                        |
|----------------|-----------------------------------|
| Frontend       | Streamlit (Python)                |
| Backend/API    | Python + FastAPI-ready structure  |
| Machine Learning | scikit-learn, XGBoost, SHAP    |
| Database       | SQLite (dev) / PostgreSQL (prod)  |
| Authentication | JWT + SHA-256 password hashing    |
| PDF Reports    | ReportLab                         |
| Deployment     | Docker + Docker Compose           |

---

## 📁 Project Structure <a name="structure"></a>

```
diabetes_project/
├── app.py                    # Main Streamlit entry point
├── requirements.txt          # Python dependencies
├── Dockerfile                # Docker image definition
├── docker-compose.yml        # Docker Compose config
├── README.md
│
├── frontend/                 # All Streamlit page files
│   ├── page_home.py          # Home & landing page
│   ├── page_auth.py          # Login & Registration
│   ├── page_dashboard.py     # Patient dashboard
│   ├── page_prediction.py    # Risk prediction form
│   ├── page_history.py       # History & trend charts
│   ├── page_doctor.py        # Doctor contact (WA + Email)
│   ├── page_admin.py         # Admin analytics dashboard
│   └── page_reports.py       # PDF & CSV export
│
├── models/
│   ├── ml_pipeline.py        # Full ML pipeline (train + predict)
│   ├── best_model.pkl        # Serialised best model (generated)
│   └── model_meta.json       # Model metrics & feature importance
│
├── database/
│   ├── db_manager.py         # All CRUD database operations
│   ├── schema.sql            # Raw SQL schema reference
│   └── diabetes_system.db    # SQLite database (generated)
│
├── utils/
│   ├── auth.py               # JWT + password hashing
│   └── pdf_report.py         # PDF report generator
│
├── api/                      # FastAPI endpoints (future expansion)
├── assets/                   # Static assets
├── config/                   # Configuration files
└── notebooks/                # Jupyter notebooks for EDA
```

---

## 🚀 Installation & Setup <a name="setup"></a>

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)
- Docker (optional, for containerised deployment)

### Step 1 — Clone or Download the Project

```bash
cd diabetes_project
```

### Step 2 — Create Virtual Environment

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Train the Machine Learning Model

```bash
python models/ml_pipeline.py
```

This will:
- Generate a synthetic training dataset (replace with real Kaggle data in production)
- Train Logistic Regression, Random Forest, and XGBoost models
- Evaluate all models and select the best performer
- Save the best model to `models/best_model.pkl`
- Save metrics to `models/model_meta.json`

---

## ▶️ Running the Application <a name="running"></a>

```bash
streamlit run app.py
```

Open your browser at: **http://localhost:8501**

### Default Demo Credentials

| Role    | Email                  | Password  |
|---------|------------------------|-----------|
| Admin   | admin@diabetes.ai      | Admin@123 |
| Patient | patient@test.com       | Test@123  |

> **Note:** Register new accounts via the Registration page.

---

## 📱 System Pages <a name="pages"></a>

| Page                  | URL Key        | Description                                          |
|-----------------------|----------------|------------------------------------------------------|
| 🏠 Home               | `home`         | Hero, features, statistics, awareness tips           |
| 🔑 Login / Register   | `auth`         | Secure JWT authentication, patient registration      |
| 📊 Patient Dashboard  | `dashboard`    | Personalised overview, risk status, quick actions    |
| 🔬 Risk Prediction    | `prediction`   | 12-feature form, SHAP explanation, recommendations   |
| 📈 History & Trends   | `history`      | Trend charts, intelligent health insights            |
| 👨‍⚕️ Doctor Contact   | `doctor`       | WhatsApp + Email consultation integration            |
| ⚙️ Admin Analytics    | `admin`        | Population analytics, model metrics, all records     |
| 📄 Reports & Export   | `reports`      | PDF download, CSV export, print                      |

---

## 🤖 Machine Learning Pipeline <a name="ml"></a>

### Input Features

| Category   | Feature              | Type       |
|------------|----------------------|------------|
| Demographic | Age                 | Numerical  |
| Demographic | Gender              | Categorical|
| Lifestyle  | Smoking Status       | Categorical|
| Lifestyle  | Physical Activity    | Categorical|
| Lifestyle  | Alcohol Consumption  | Categorical|
| Lifestyle  | Sleep Duration       | Numerical  |
| Clinical   | BMI                 | Numerical  |
| Clinical   | Blood Pressure       | Numerical  |
| Clinical   | Glucose Level        | Numerical  |
| Clinical   | Cholesterol Level    | Numerical  |
| Clinical   | Heart Disease        | Binary     |
| Clinical   | Hypertension         | Binary     |

### Output
- **Risk Level:** High Risk / Medium Risk / Low Risk
- **Probability Scores:** % for each class
- **Confidence:** % of the predicted class
- **SHAP Values:** Feature-level explanation

### Models Compared
1. **Logistic Regression** — Baseline probabilistic model
2. **Random Forest** — Ensemble decision tree method
3. **XGBoost** — Gradient-boosted trees (usually best performer)

### Evaluation Metrics
- Accuracy, Precision, Recall, F1-Score, AUC-ROC

---

## 🗄️ Database Schema <a name="database"></a>

### `users` table
Stores patient and admin accounts.

| Column        | Type    | Description              |
|---------------|---------|--------------------------|
| id            | INTEGER | Primary key              |
| full_name     | TEXT    | Patient full name        |
| email         | TEXT    | Unique email (login)     |
| phone         | TEXT    | Phone number             |
| gender        | TEXT    | Male/Female/Other        |
| age           | INTEGER | Age in years             |
| password_hash | TEXT    | Salted SHA-256 hash      |
| role          | TEXT    | patient / admin / doctor |

### `predictions` table
Every prediction stored permanently.

| Column          | Type    | Description                      |
|-----------------|---------|----------------------------------|
| id              | INTEGER | Primary key                      |
| user_id         | INTEGER | Foreign key → users              |
| prediction_date | TEXT    | Timestamp of assessment          |
| age … hypert.   | VARIOUS | All 12 input features            |
| risk_level      | TEXT    | High/Medium/Low Risk             |
| high/med/low_prob | REAL  | Probability for each class       |
| confidence      | REAL    | Confidence %                     |
| recommendations | TEXT    | Personalised advice text         |

---

## 🐳 Docker Deployment <a name="docker"></a>

### Quick Start

```bash
# Build and start
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

Application available at: **http://localhost:8501**

### Environment Variables

```bash
SECRET_KEY=your_strong_secret_key_here
```

---

## 👥 Team Members <a name="team"></a>

| Name                         | Registration No.      |
|------------------------------|-----------------------|
| Tafawa Abubakary Fussy       | EASTC/BDTS/24/01283   |
| Stanslaus Thomas Mrope       | EASTC/BDTS/24/01313   |
| Ridhiwani Issa Mlweta        | EASTC/BDTS/24/00923   |
| Rachel Peter Tupa            | EASTC/BDTS/24/01403   |
| Elisha Christopher Mbonabucha| EASTC/BDTS/24/01537   |

**Supervisor:** Dr. Bernada Sianga  
**Institution:** EASTC — Eastern Africa Statistical Training Centre  
**Academic Year:** 2025/2026

---

## 📚 References

- IDF Diabetes Atlas, 10th Edition (2021)
- Saeedi et al. (2019) — Global diabetes prevalence estimates
- Zheng, Ley & Hu (2018) — Global aetiology and epidemiology of type 2 diabetes
- Khokhar et al. (2025) — Explainable AI in diabetes prediction
- Kee et al. (2023) — AI applications in diabetes care (systematic review)

---

*© 2026 EASTC BDTS Research Project · AI-Based Diabetes Risk Prediction*
