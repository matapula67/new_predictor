"""
frontend/page_dashboard.py
==========================
Patient Dashboard — rich HTML+CSS cards, metrics, quick actions.
"""

import streamlit as st
import pandas as pd
from database.db_manager import get_patient_predictions


DASH_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.dash-wrap * { box-sizing: border-box; font-family: 'Inter', sans-serif; }

.welcome-banner {
    background: linear-gradient(135deg, #0D47A1 0%, #1976D2 60%, #42A5F5 100%);
    color: white; padding: 32px 36px; border-radius: 20px;
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 24px; box-shadow: 0 8px 32px rgba(13,71,161,0.3);
}
.welcome-left h2  { margin: 0 0 6px; font-size: 1.7em; font-weight: 800; }
.welcome-left p   { margin: 0; opacity: 0.85; font-size: 0.92em; }
.risk-pill {
    padding: 10px 24px; border-radius: 30px; font-weight: 800;
    font-size: 1em; text-align: center; min-width: 160px;
}
.risk-pill.high   { background: #EF5350; color: white; }
.risk-pill.medium { background: #FFA726; color: white; }
.risk-pill.low    { background: #66BB6A; color: white; }
.risk-pill.none   { background: rgba(255,255,255,0.25); color: white; }

.profile-card {
    background: white; border-radius: 18px; padding: 24px;
    box-shadow: 0 4px 24px rgba(0,0,0,0.08); height: 100%;
}
.profile-row { display: flex; justify-content: space-between;
               padding: 8px 0; border-bottom: 1px solid #F5F5F5; font-size:0.88em; }
.profile-row:last-child { border-bottom: none; }
.profile-label { color: #888; font-weight: 500; }
.profile-value { color: #1A1A2E; font-weight: 600; }

.section-hdr {
    font-size: 1.1em; font-weight: 800; color: #0D47A1;
    margin: 24px 0 14px; padding-bottom: 6px;
    border-bottom: 2px solid #E3F2FD;
}

.quick-btn {
    background: white; border: 2px solid #E3F2FD;
    border-radius: 16px; padding: 18px 14px; text-align: center;
    cursor: pointer; transition: all 0.25s; margin-bottom: 8px;
}
.quick-btn:hover {
    border-color: #1976D2; background: #E3F2FD;
    transform: translateY(-3px); box-shadow: 0 6px 20px rgba(25,118,210,0.15);
}
.quick-btn-icon  { font-size: 1.8em; margin-bottom: 6px; }
.quick-btn-label { font-size: 0.82em; font-weight: 700; color: #0D47A1; }

.rec-item {
    background: #F0F7FF; border-left: 4px solid #1976D2;
    padding: 10px 14px; border-radius: 0 10px 10px 0;
    font-size: 0.85em; color: #333; margin-bottom: 6px;
}
</style>
"""


def render_patient_dashboard():
    user = st.session_state.get("user")
    if not user:
        st.error("Please login to view your dashboard.")
        return

    st.markdown(DASH_CSS, unsafe_allow_html=True)

    predictions = get_patient_predictions(user["id"])
    latest = predictions[0] if predictions else None

    risk_now = latest["risk_level"] if latest else "No Assessment"
    pill_cls = {"High Risk": "high", "Medium Risk": "medium",
                "Low Risk": "low"}.get(risk_now, "none")

    # ── Welcome Banner ────────────────────────────────────────
    st.markdown(f"""
    <div class="dash-wrap">
      <div class="welcome-banner">
        <div class="welcome-left">
          <h2>👋 Welcome, {user['full_name']}!</h2>
          <p>Here is your personal diabetes health overview · {len(predictions)} assessment(s) on record</p>
        </div>
        <div>
          <div style="font-size:0.75em; opacity:0.75; margin-bottom:6px; text-align:center;">CURRENT STATUS</div>
          <div class="risk-pill {pill_cls}">{risk_now}</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Profile + Recent Assessment ───────────────────────────
    col_left, col_right = st.columns([1, 2])

    with col_left:
        st.markdown('<div class="section-hdr">👤 Patient Profile</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="profile-card">
          <div class="profile-row">
            <span class="profile-label">Full Name</span>
            <span class="profile-value">{user['full_name']}</span>
          </div>
          <div class="profile-row">
            <span class="profile-label">Email</span>
            <span class="profile-value">{user['email']}</span>
          </div>
          <div class="profile-row">
            <span class="profile-label">Phone</span>
            <span class="profile-value">{user.get('phone') or '—'}</span>
          </div>
          <div class="profile-row">
            <span class="profile-label">Gender</span>
            <span class="profile-value">{user.get('gender') or '—'}</span>
          </div>
          <div class="profile-row">
            <span class="profile-label">Age</span>
            <span class="profile-value">{user.get('age') or '—'} years</span>
          </div>
          <div class="profile-row">
            <span class="profile-label">Role</span>
            <span class="profile-value">{user.get('role','patient').capitalize()}</span>
          </div>
          <div class="profile-row">
            <span class="profile-label">Assessments</span>
            <span class="profile-value">{len(predictions)}</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="section-hdr">📊 Latest Assessment</div>',
                    unsafe_allow_html=True)
        if latest:
            m1, m2, m3 = st.columns(3)
            m1.metric("Risk Level",    latest["risk_level"])
            m2.metric("Confidence",    f"{latest['confidence']:.1f}%")
            m3.metric("Glucose",       f"{latest['glucose_level']} mg/dL")
            m4, m5, m6 = st.columns(3)
            m4.metric("BMI",           f"{latest['bmi']}")
            m5.metric("Blood Pressure",f"{latest['blood_pressure']} mmHg")
            m6.metric("Date",          str(latest["prediction_date"])[:10])

            st.markdown('<div class="section-hdr">💊 Health Recommendations</div>',
                        unsafe_allow_html=True)
            recs = latest.get("recommendations", "").split("\n")
            for r in recs[:5]:
                if r.strip():
                    st.markdown(f'<div class="rec-item">{r.strip()}</div>',
                                unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="background:#FFF8E1; border:2px dashed #FFA726; border-radius:16px;
                        padding:40px; text-align:center; color:#E65100;">
                <div style="font-size:3em; margin-bottom:12px;">📭</div>
                <div style="font-weight:700; font-size:1.1em;">No Assessments Yet</div>
                <div style="font-size:0.88em; margin-top:6px;">
                    Take your first diabetes risk assessment to start tracking your health.
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ── Quick Actions ─────────────────────────────────────────
    st.markdown('<div class="section-hdr">⚡ Quick Actions</div>', unsafe_allow_html=True)
    q1, q2, q3, q4 = st.columns(4)
    with q1:
        if st.button("🔬  Predict Risk", use_container_width=True):
            st.session_state["page"] = "prediction"; st.rerun()
    with q2:
        if st.button("📈  View History", use_container_width=True):
            st.session_state["page"] = "history"; st.rerun()
    with q3:
        if st.button("👨‍⚕️  Contact Doctor", use_container_width=True):
            st.session_state["page"] = "doctor"; st.rerun()
    with q4:
        if st.button("📄  Download Report", use_container_width=True):
            st.session_state["page"] = "reports"; st.rerun()

    # ── History Table ─────────────────────────────────────────
    if predictions:
        st.markdown('<div class="section-hdr">📚 Recent Assessment History</div>',
                    unsafe_allow_html=True)
        df = pd.DataFrame(predictions[:8])[[
            "prediction_date","risk_level","bmi","glucose_level","blood_pressure","confidence"
        ]].copy()
        df.columns = ["Date","Risk Level","BMI","Glucose (mg/dL)","BP (mmHg)","Confidence%"]
        df["Date"] = df["Date"].str[:16]
        st.dataframe(df, use_container_width=True, hide_index=True)
