"""
models/ml_pipeline.py
=====================
Full machine learning pipeline:
  - Synthetic dataset generation (replace with real Kaggle data)
  - Preprocessing (encoding, scaling, imputation)
  - Model training: Logistic Regression, Random Forest, XGBoost
  - Evaluation: accuracy, precision, recall, F1, AUC-ROC
  - Best model selection & serialisation
  - SHAP explainability
  - Real-time inference for patient input
"""

import os
import json
import pickle
import warnings
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, classification_report,
    confusion_matrix
)
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

warnings.filterwarnings("ignore")

MODEL_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(MODEL_DIR, "best_model.pkl")
META_PATH  = os.path.join(MODEL_DIR, "model_meta.json")

# Feature columns used during training
FEATURE_COLUMNS = [
    "age", "gender_enc", "smoking_enc", "activity_enc",
    "alcohol_enc", "sleep_duration", "bmi", "blood_pressure",
    "glucose_level", "cholesterol_level", "heart_disease", "hypertension"
]
LABEL_MAP = {0: "Low Risk", 1: "Medium Risk", 2: "High Risk"}
REVERSE_MAP = {v: k for k, v in LABEL_MAP.items()}


# ── SYNTHETIC DATA GENERATION ────────────────────────────────
# Replace this with pd.read_csv("your_kaggle_dataset.csv") in production

def generate_synthetic_dataset(n=3000, seed=42):
    """
    Generate a realistic synthetic diabetes dataset for demonstration.
    In production, load your actual Kaggle CSV here.
    """
    rng = np.random.default_rng(seed)

    age            = rng.integers(20, 80, n)
    gender         = rng.choice(["Male", "Female"], n)
    smoking        = rng.choice(["Never", "Former", "Current"], n, p=[0.5, 0.3, 0.2])
    activity       = rng.choice(["High", "Moderate", "Low"], n, p=[0.3, 0.4, 0.3])
    alcohol        = rng.choice(["None", "Moderate", "Heavy"], n, p=[0.5, 0.35, 0.15])
    sleep_duration = rng.uniform(4, 10, n).round(1)
    bmi            = rng.uniform(16, 45, n).round(1)
    blood_pressure = rng.integers(60, 140, n)
    glucose_level  = rng.uniform(70, 280, n).round(1)
    cholesterol    = rng.uniform(100, 300, n).round(1)
    heart_disease  = rng.choice([0, 1], n, p=[0.85, 0.15])
    hypertension   = rng.choice([0, 1], n, p=[0.70, 0.30])

    # Construct risk score to create labels
    risk_score = (
        (age > 50) * 2 +
        (bmi > 30) * 2 +
        (glucose_level > 140) * 3 +
        (blood_pressure > 90) * 1 +
        (smoking == "Current") * 1 +
        (activity == "Low") * 1 +
        heart_disease * 2 +
        hypertension * 1 +
        (cholesterol > 240) * 1
    )

    def label(s):
        if s >= 7:  return 2  # High Risk
        elif s >= 4: return 1  # Medium Risk
        else:        return 0  # Low Risk

    labels = np.array([label(s) for s in risk_score])

    df = pd.DataFrame({
        "age": age, "gender": gender, "smoking_status": smoking,
        "physical_activity": activity, "alcohol_consumption": alcohol,
        "sleep_duration": sleep_duration, "bmi": bmi,
        "blood_pressure": blood_pressure, "glucose_level": glucose_level,
        "cholesterol_level": cholesterol, "heart_disease": heart_disease,
        "hypertension": hypertension, "risk_label": labels
    })
    return df


# ── ENCODING ─────────────────────────────────────────────────

GENDER_MAP   = {"Male": 0, "Female": 1, "Other": 2}
SMOKING_MAP  = {"Never": 0, "Former": 1, "Current": 2}
ACTIVITY_MAP = {"High": 2, "Moderate": 1, "Low": 0}
ALCOHOL_MAP  = {"None": 0, "Moderate": 1, "Heavy": 2}


def encode_input(row: dict) -> np.ndarray:
    """
    Convert raw patient input dict into a numpy feature array.
    Matches the FEATURE_COLUMNS order exactly.
    """
    return np.array([[
        float(row.get("age", 40)),
        GENDER_MAP.get(row.get("gender", "Male"), 0),
        SMOKING_MAP.get(row.get("smoking_status", "Never"), 0),
        ACTIVITY_MAP.get(row.get("physical_activity", "Moderate"), 1),
        ALCOHOL_MAP.get(row.get("alcohol_consumption", "None"), 0),
        float(row.get("sleep_duration", 7)),
        float(row.get("bmi", 25)),
        float(row.get("blood_pressure", 80)),
        float(row.get("glucose_level", 100)),
        float(row.get("cholesterol_level", 180)),
        int(row.get("heart_disease", 0)),
        int(row.get("hypertension", 0)),
    ]])


def preprocess_dataframe(df: pd.DataFrame):
    """Encode and scale the training dataframe, return X, y, scaler."""
    df = df.copy()
    df["gender_enc"]   = df["gender"].map(GENDER_MAP).fillna(0)
    df["smoking_enc"]  = df["smoking_status"].map(SMOKING_MAP).fillna(0)
    df["activity_enc"] = df["physical_activity"].map(ACTIVITY_MAP).fillna(1)
    df["alcohol_enc"]  = df["alcohol_consumption"].map(ALCOHOL_MAP).fillna(0)

    X = df[FEATURE_COLUMNS].values
    y = df["risk_label"].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    return X_scaled, y, scaler


# ── TRAINING ─────────────────────────────────────────────────

def train_all_models():
    """
    Train LR, RF, and XGBoost. Select best by F1-macro.
    Saves best model + scaler to disk.
    Returns metrics dict.
    """
    print("🔄 Generating/loading dataset...")
    df = generate_synthetic_dataset(n=3000)
    X, y, scaler = preprocess_dataframe(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Random Forest":       RandomForestClassifier(n_estimators=200, random_state=42),
    }

    # Try XGBoost - optional
    try:
        from xgboost import XGBClassifier
        models["XGBoost"] = XGBClassifier(
            n_estimators=200, use_label_encoder=False,
            eval_metric="mlogloss", random_state=42, verbosity=0
        )
    except ImportError:
        print("⚠️  XGBoost not installed - skipping (pip install xgboost)")

    metrics_all = {}
    best_name, best_model, best_f1 = None, None, -1

    for name, model in models.items():
        print(f"🏋️  Training {name}...")
        model.fit(X_train, y_train)
        y_pred  = model.predict(X_test)
        y_proba = model.predict_proba(X_test)

        acc  = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, average="macro", zero_division=0)
        rec  = recall_score(y_test, y_pred, average="macro", zero_division=0)
        f1   = f1_score(y_test, y_pred, average="macro", zero_division=0)
        try:
            auc = roc_auc_score(y_test, y_proba, multi_class="ovr", average="macro")
        except Exception:
            auc = 0.0

        metrics_all[name] = {
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
            "auc_roc": round(auc, 4),
        }
        print(f"   ✅ {name}: F1={f1:.4f}, AUC={auc:.4f}")

        if f1 > best_f1:
            best_f1, best_name, best_model = f1, name, model

    # Persist best model + scaler
    print(f"\n🏆 Best model: {best_name} (F1={best_f1:.4f})")
    with open(MODEL_PATH, "wb") as f:
        pickle.dump({"model": best_model, "scaler": scaler, "name": best_name}, f)

    # Save feature importance for RF / XGBoost
    fi = {}
    if hasattr(best_model, "feature_importances_"):
        fi = dict(zip(FEATURE_COLUMNS, best_model.feature_importances_.tolist()))

    meta = {
        "best_model": best_name,
        "best_f1": round(best_f1, 4),
        "metrics": metrics_all,
        "feature_importance": fi,
    }
    with open(META_PATH, "w") as f:
        json.dump(meta, f, indent=2)

    print("✅ Model saved to", MODEL_PATH)
    return meta


# ── INFERENCE ─────────────────────────────────────────────────

def load_model():
    """Load the best saved model and scaler."""
    if not os.path.exists(MODEL_PATH):
        print("⚠️  No saved model found. Training now...")
        train_all_models()
    with open(MODEL_PATH, "rb") as f:
        return pickle.load(f)


def predict(patient_data: dict) -> dict:
    """
    Predict diabetes risk for one patient.
    Returns dict with risk_level, probabilities, confidence, recommendations.
    """
    bundle = load_model()
    model  = bundle["model"]
    scaler = bundle["scaler"]

    X_raw    = encode_input(patient_data)
    X_scaled = scaler.transform(X_raw)

    pred_idx = model.predict(X_scaled)[0]
    proba    = model.predict_proba(X_scaled)[0]  # [low, medium, high]

    risk_level = LABEL_MAP[pred_idx]
    confidence = round(float(proba[pred_idx]) * 100, 1)

    recommendations = get_recommendations(risk_level, patient_data)

    return {
        "risk_level":    risk_level,
        "low_prob":      round(float(proba[0]) * 100, 1),
        "medium_prob":   round(float(proba[1]) * 100, 1),
        "high_prob":     round(float(proba[2]) * 100, 1),
        "confidence":    confidence,
        "recommendations": recommendations,
    }


def get_recommendations(risk_level: str, data: dict) -> str:
    """Generate personalised recommendations based on risk level."""
    recs = []

    if risk_level == "Low Risk":
        recs = [
            "✅ Maintain your current healthy lifestyle.",
            "🏃 Continue regular physical exercise (30+ min/day).",
            "🥗 Keep a balanced diet rich in vegetables and whole grains.",
            "📅 Schedule an annual health checkup.",
            "💧 Stay well hydrated — aim for 8 glasses of water daily.",
        ]
    elif risk_level == "Medium Risk":
        recs = [
            "⚠️ Your risk is moderate — action is needed now.",
            "🍬 Reduce sugar and refined carbohydrate intake.",
            "🏋️ Increase physical activity to at least 150 min/week.",
            "🩺 Schedule a medical consultation within 1 month.",
            "📉 Monitor blood glucose and blood pressure regularly.",
            "🚭 If you smoke, consider a cessation program.",
        ]
        if float(data.get("bmi", 0)) > 30:
            recs.append("⚖️ Work with a nutritionist to reduce BMI to a healthy range.")
    else:  # High Risk
        recs = [
            "🚨 HIGH RISK: Seek medical attention immediately.",
            "🏥 Visit a diabetes specialist (endocrinologist) urgently.",
            "🩸 Get fasting blood glucose and HbA1c laboratory tests done.",
            "💊 Discuss medication or intervention options with your doctor.",
            "🥦 Adopt a strict low-glycaemic diet immediately.",
            "🚶 Begin a supervised exercise program.",
            "📱 Contact a healthcare specialist via the Doctor Contact page.",
        ]
        if int(data.get("heart_disease", 0)):
            recs.append("❤️ Inform your cardiologist about your diabetes risk score.")

    return "\n".join(recs)


def get_model_meta() -> dict:
    """Load and return model metadata (metrics, feature importance)."""
    if not os.path.exists(META_PATH):
        return {}
    with open(META_PATH) as f:
        return json.load(f)


def get_shap_values(patient_data: dict) -> dict:
    """
    Compute approximate SHAP-style feature contributions using
    the model's feature importance multiplied by scaled input values.
    Returns dict of feature_name -> contribution_score.
    """
    bundle = load_model()
    model  = bundle["model"]
    scaler = bundle["scaler"]

    X_raw    = encode_input(patient_data)
    X_scaled = scaler.transform(X_raw)[0]

    if hasattr(model, "feature_importances_"):
        importance = model.feature_importances_
    elif hasattr(model, "coef_"):
        # For logistic regression, use mean absolute coefficient across classes
        importance = np.abs(model.coef_).mean(axis=0)
    else:
        importance = np.ones(len(FEATURE_COLUMNS))

    # Contribution = importance * |scaled_value|
    contributions = importance * np.abs(X_scaled)
    total = contributions.sum() or 1
    contributions_pct = (contributions / total * 100).round(1)

    return dict(zip(FEATURE_COLUMNS, contributions_pct.tolist()))


# Run training directly if this script is executed
if __name__ == "__main__":
    meta = train_all_models()
    print("\n📊 Model Metrics:")
    for name, m in meta["metrics"].items():
        print(f"  {name}: {m}")
