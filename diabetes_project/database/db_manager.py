"""
database/db_manager.py
======================
Database connection and all CRUD operations for the Diabetes Risk System.
Uses SQLite for simplicity (can be swapped to PostgreSQL via SQLAlchemy).
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "diabetes_system.db")


def get_connection():
    """Return a SQLite connection with row factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    """Create all tables if they don't exist yet."""
    conn = get_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            gender TEXT,
            age INTEGER,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'patient',
            created_at TEXT DEFAULT (datetime('now')),
            last_login TEXT
        )
    """)

    # Predictions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            prediction_date TEXT DEFAULT (datetime('now')),
            age INTEGER,
            gender TEXT,
            smoking_status TEXT,
            physical_activity TEXT,
            alcohol_consumption TEXT,
            sleep_duration REAL,
            bmi REAL,
            blood_pressure INTEGER,
            glucose_level REAL,
            cholesterol_level REAL,
            heart_disease INTEGER DEFAULT 0,
            hypertension INTEGER DEFAULT 0,
            risk_level TEXT,
            high_prob REAL,
            medium_prob REAL,
            low_prob REAL,
            confidence REAL,
            recommendations TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Appointments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            doctor_name TEXT,
            appointment_date TEXT,
            notes TEXT,
            status TEXT DEFAULT 'pending',
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Doctor-contact log table — records every time a patient reaches out
    # to a doctor (via WhatsApp or Email) so doctors/admins can see who
    # has been contacted, by whom, and how.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doctor_contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            doctor_name TEXT,
            doctor_target TEXT,
            method TEXT,
            status TEXT,
            message TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


# ── USER OPERATIONS ──────────────────────────────────────────

def create_user(full_name, email, phone, gender, age, password_hash, role="patient"):
    """Insert a new user and return the new row id."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO users (full_name, email, phone, gender, age, password_hash, role)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (full_name, email, phone, gender, age, password_hash, role))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None  # email already exists
    finally:
        conn.close()


def get_user_by_email(email):
    """Fetch one user dict by email, or None."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_id(user_id):
    """Fetch one user dict by id, or None."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def update_last_login(user_id):
    conn = get_connection()
    conn.execute("UPDATE users SET last_login = datetime('now') WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()


def get_all_users():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, full_name, email, phone, gender, age, role, created_at FROM users")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── PREDICTION OPERATIONS ────────────────────────────────────

def save_prediction(user_id, data: dict, result: dict):
    """
    Save a prediction result linked to a user.
    data   = input form dict
    result = {'risk_level','high_prob','medium_prob','low_prob','confidence','recommendations'}
    """
    conn = get_connection()
    conn.execute("""
        INSERT INTO predictions (
            user_id, age, gender, smoking_status, physical_activity,
            alcohol_consumption, sleep_duration, bmi, blood_pressure,
            glucose_level, cholesterol_level, heart_disease, hypertension,
            risk_level, high_prob, medium_prob, low_prob, confidence, recommendations
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        user_id,
        data.get("age"), data.get("gender"), data.get("smoking_status"),
        data.get("physical_activity"), data.get("alcohol_consumption"),
        data.get("sleep_duration"), data.get("bmi"), data.get("blood_pressure"),
        data.get("glucose_level"), data.get("cholesterol_level"),
        int(data.get("heart_disease", 0)), int(data.get("hypertension", 0)),
        result["risk_level"], result["high_prob"], result["medium_prob"],
        result["low_prob"], result["confidence"], result["recommendations"]
    ))
    conn.commit()
    conn.close()


def get_patient_predictions(user_id):
    """Return all predictions for a patient ordered newest first."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM predictions WHERE user_id = ?
        ORDER BY prediction_date DESC
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_predictions():
    """Return all predictions (for admin analytics)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*, u.full_name, u.email
        FROM predictions p
        JOIN users u ON p.user_id = u.id
        ORDER BY p.prediction_date DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_statistics():
    """Return aggregated stats for admin dashboard."""
    conn = get_connection()
    cursor = conn.cursor()

    stats = {}
    cursor.execute("SELECT COUNT(*) as c FROM users WHERE role='patient'")
    stats["total_patients"] = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) as c FROM predictions")
    stats["total_predictions"] = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) as c FROM predictions WHERE risk_level='High Risk'")
    stats["high_risk"] = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) as c FROM predictions WHERE risk_level='Medium Risk'")
    stats["medium_risk"] = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) as c FROM predictions WHERE risk_level='Low Risk'")
    stats["low_risk"] = cursor.fetchone()["c"]

    conn.close()
    return stats


# ── DOCTOR-CONTACT LOG OPERATIONS ────────────────────────────

def log_doctor_contact(user_id, doctor_name, doctor_target, method, status, message=""):
    """
    Record that a patient tried to contact a doctor.
    method  = 'whatsapp' | 'email'
    status  = 'sent' | 'failed' | 'opened'
    """
    conn = get_connection()
    conn.execute("""
        INSERT INTO doctor_contacts (user_id, doctor_name, doctor_target, method, status, message)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, doctor_name, doctor_target, method, status, message))
    conn.commit()
    conn.close()


def get_patient_latest_contact(user_id):
    """Return the most recent doctor-contact record for one patient, or None."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM doctor_contacts WHERE user_id = ?
        ORDER BY created_at DESC LIMIT 1
    """, (user_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_patient_contacts(user_id):
    """Return every doctor-contact attempt for one patient, newest first."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM doctor_contacts WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_doctor_contacts():
    """Return every doctor-contact record, newest first (for the doctor dashboard)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM doctor_contacts ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_patients_overview():
    """
    Return one row per registered patient with:
      - basic profile info
      - their latest risk assessment (if any)
      - total number of assessments
      - whether they have contacted a doctor, and if so, who/how/when
    Used by the Doctor Dashboard.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, full_name, email, phone, gender, age, created_at, last_login
        FROM users WHERE role = 'patient'
        ORDER BY created_at DESC
    """)
    patients = [dict(r) for r in cursor.fetchall()]

    for p in patients:
        cursor.execute("""
            SELECT risk_level, confidence, prediction_date
            FROM predictions WHERE user_id = ?
            ORDER BY prediction_date DESC LIMIT 1
        """, (p["id"],))
        latest = cursor.fetchone()
        p["latest_risk"] = latest["risk_level"] if latest else "No Assessment"
        p["latest_confidence"] = latest["confidence"] if latest else None
        p["latest_assessment_date"] = latest["prediction_date"] if latest else None

        cursor.execute("SELECT COUNT(*) as c FROM predictions WHERE user_id = ?", (p["id"],))
        p["total_assessments"] = cursor.fetchone()["c"]

        cursor.execute("""
            SELECT doctor_name, doctor_target, method, status, created_at
            FROM doctor_contacts WHERE user_id = ?
            ORDER BY created_at DESC LIMIT 1
        """, (p["id"],))
        contact = cursor.fetchone()
        if contact:
            p["contacted_doctor"] = True
            p["contact_doctor_name"] = contact["doctor_name"]
            p["contact_target"] = contact["doctor_target"]
            p["contact_method"] = contact["method"]
            p["contact_status"] = contact["status"]
            p["contact_date"] = contact["created_at"]
        else:
            p["contacted_doctor"] = False
            p["contact_doctor_name"] = None
            p["contact_target"] = None
            p["contact_method"] = None
            p["contact_status"] = None
            p["contact_date"] = None

    conn.close()
    return patients
