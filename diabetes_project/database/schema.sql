-- ============================================================
-- DIABETES RISK PREDICTION SYSTEM - DATABASE SCHEMA
-- ============================================================

-- USERS TABLE: stores patient and admin accounts
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    gender TEXT CHECK(gender IN ('Male','Female','Other')),
    age INTEGER,
    password_hash TEXT NOT NULL,
    role TEXT DEFAULT 'patient' CHECK(role IN ('patient','admin','doctor')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- PREDICTIONS TABLE: stores every risk prediction per patient
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- Demographic
    age INTEGER,
    gender TEXT,
    -- Lifestyle
    smoking_status TEXT,
    physical_activity TEXT,
    alcohol_consumption TEXT,
    sleep_duration REAL,
    -- Clinical
    bmi REAL,
    blood_pressure INTEGER,
    glucose_level REAL,
    cholesterol_level REAL,
    heart_disease INTEGER DEFAULT 0,
    hypertension INTEGER DEFAULT 0,
    -- Output
    risk_level TEXT CHECK(risk_level IN ('High Risk','Medium Risk','Low Risk')),
    high_prob REAL,
    medium_prob REAL,
    low_prob REAL,
    confidence REAL,
    recommendations TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- APPOINTMENTS TABLE
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    doctor_name TEXT,
    appointment_date TEXT,
    notes TEXT,
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Insert a default admin user (password: admin123)
INSERT OR IGNORE INTO users (full_name, email, phone, gender, age, password_hash, role)
VALUES ('System Admin', 'admin@diabetes.ai', '+255700000000', 'Other', 30,
        '$2b$12$placeholder_hash_for_admin', 'admin');
