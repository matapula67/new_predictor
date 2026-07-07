"""
frontend/page_doctor_dashboard.py
==================================
Doctor Dashboard — shown only to users who registered AND logged in as
'doctor'. Lists every registered patient together with their latest
diabetes risk assessment and whether/how they have contacted a doctor.

Per project requirements, this page intentionally does NOT show:
  - Total Patients counter
  - Model Accuracy
  - High Risk Cases counter
  - Assessments Done counter
"""

import streamlit as st
import pandas as pd
from database.db_manager import (
    get_patients_overview, get_patient_predictions, get_patient_contacts,
)
from utils.export_widget import render_export_section
from utils.i18n import t

DOC_DASH_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.docdash-wrap * { box-sizing:border-box; font-family:'Inter',sans-serif; }

.docdash-header {
    background: linear-gradient(135deg,#004D40,#00695C,#00897B);
    color:white; padding:32px 36px; border-radius:20px;
    text-align:center; margin-bottom:28px;
    box-shadow:0 8px 32px rgba(0,77,64,0.3);
}
.docdash-header h2 { margin:0 0 6px; font-size:1.8em; font-weight:800; }
.docdash-header p  { margin:0; opacity:0.85; font-size:0.9em; }

.section-hdr {
    font-size:1.1em; font-weight:800; color:#00695C;
    margin:24px 0 14px; padding-bottom:6px;
    border-bottom:2px solid #E0F2F1;
}

.patient-card {
    background:white; border-radius:16px; padding:18px 20px;
    box-shadow:0 4px 20px rgba(0,0,0,0.07); margin-bottom:12px;
    border-left:5px solid #B0BEC5;
}
.patient-card.high   { border-left-color:#EF5350; }
.patient-card.medium { border-left-color:#FFA726; }
.patient-card.low    { border-left-color:#66BB6A; }
.patient-card.none   { border-left-color:#B0BEC5; }

.patient-name { font-weight:800; color:#004D40; font-size:1.02em; }
.patient-meta { font-size:0.82em; color:#777; margin-top:2px; }

.risk-chip {
    display:inline-block; padding:4px 14px; border-radius:20px;
    font-weight:700; font-size:0.78em; color:white;
}
.risk-chip.high   { background:#EF5350; }
.risk-chip.medium { background:#FFA726; }
.risk-chip.low    { background:#66BB6A; }
.risk-chip.none   { background:#B0BEC5; }

.contact-yes { color:#2E7D32; font-weight:700; }
.contact-no  { color:#C62828; font-weight:700; }

.detail-grid {
    display:grid; grid-template-columns:repeat(4,1fr); gap:10px;
    margin:10px 0 6px;
}
.detail-item {
    background:#F5F7F8; border-radius:10px; padding:10px 12px;
}
.detail-label { font-size:0.72em; color:#888; text-transform:uppercase; letter-spacing:0.5px; }
.detail-value { font-size:0.92em; color:#1A1A1A; font-weight:700; margin-top:2px; }

.contact-status-badge {
    display:inline-block; padding:3px 12px; border-radius:14px;
    font-size:0.75em; font-weight:700; color:white;
}
.contact-status-badge.sent, .contact-status-badge.opened { background:#2E7D32; }
.contact-status-badge.failed { background:#C62828; }
</style>
"""


def render_doctor_dashboard():
    user = st.session_state.get("user")
    if not user or user["role"] != "doctor":
        st.error("🔒 Doctor access only.")
        return

    st.markdown(DOC_DASH_CSS, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="docdash-wrap">
      <div class="docdash-header">
        <div style="font-size:2.4em;margin-bottom:10px;">🩺</div>
        <h2>Welcome, Dr. {user['full_name']}</h2>
        <p>Patient registry · risk reports · consultation contact status</p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    patients = get_patients_overview()

    if not patients:
        st.info("📭 No patients have registered yet.")
        return

    # ── Filters ──────────────────────────────────────────────
    f1, f2 = st.columns([2, 1])
    with f1:
        search = st.text_input("🔎 Search patient by name or email", "")
    with f2:
        risk_filter = st.selectbox(
            "Filter by risk level",
            ["All", "High Risk", "Medium Risk", "Low Risk", "No Assessment"]
        )

    filtered = patients
    if search:
        s = search.lower()
        filtered = [p for p in filtered
                    if s in (p["full_name"] or "").lower() or s in (p["email"] or "").lower()]
    if risk_filter != "All":
        filtered = [p for p in filtered if p["latest_risk"] == risk_filter]

    st.markdown(f'<div class="section-hdr">👥 Registered Patients ({len(filtered)})</div>',
                unsafe_allow_html=True)

    risk_cls_map = {"High Risk": "high", "Medium Risk": "medium", "Low Risk": "low"}

    for p in filtered:
        cls = risk_cls_map.get(p["latest_risk"], "none")
        if p["contacted_doctor"]:
            contact_html = (
                f'<span class="contact-yes">✅ Contacted</span> — '
                f'{p["contact_doctor_name"] or "Unknown doctor"} '
                f'via <strong>{(p["contact_method"] or "").capitalize()}</strong> '
                f'(status: {p["contact_status"]}) on {str(p["contact_date"])[:16]}'
            )
        else:
            contact_html = '<span class="contact-no">❌ Has not contacted a doctor</span>'

        conf_txt = f'{p["latest_confidence"]:.1f}%' if p["latest_confidence"] is not None else "—"
        date_txt = str(p["latest_assessment_date"])[:16] if p["latest_assessment_date"] else "—"

        st.markdown(f"""
        <div class="patient-card {cls}">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                <div>
                    <div class="patient-name">👤 {p['full_name']}</div>
                    <div class="patient-meta">
                        📧 {p['email']} &nbsp;|&nbsp; 📱 {p.get('phone') or '—'} &nbsp;|&nbsp;
                        Assessments: {p['total_assessments']} &nbsp;|&nbsp;
                        Last assessment: {date_txt}
                    </div>
                </div>
                <div style="text-align:right;">
                    <span class="risk-chip {cls}">{p['latest_risk']}</span><br>
                    <span style="font-size:0.78em; color:#888;">Confidence: {conf_txt}</span>
                </div>
            </div>
            <div style="margin-top:10px; font-size:0.85em;">{contact_html}</div>
        </div>
        """, unsafe_allow_html=True)

        # ── Full patient detail (age, smoking history, weight/BMI, etc.,
        #    all assessments, and full doctor-contact log) ─────────────
        with st.expander(f"🔎 View full details — {p['full_name']}"):
            st.markdown(f"""
            <div class="detail-grid">
                <div class="detail-item"><div class="detail-label">Full Name</div>
                    <div class="detail-value">{p['full_name']}</div></div>
                <div class="detail-item"><div class="detail-label">Email</div>
                    <div class="detail-value">{p['email']}</div></div>
                <div class="detail-item"><div class="detail-label">Phone</div>
                    <div class="detail-value">{p.get('phone') or '—'}</div></div>
                <div class="detail-item"><div class="detail-label">Gender / Age</div>
                    <div class="detail-value">{p.get('gender') or '—'} · {p.get('age') or '—'} yrs</div></div>
            </div>
            """, unsafe_allow_html=True)

            assessments = get_patient_predictions(p["id"])
            if assessments:
                st.markdown("**📋 All Risk Assessments**")
                a_df = pd.DataFrame(assessments)[[
                    "prediction_date", "risk_level", "confidence", "age",
                    "smoking_status", "physical_activity", "alcohol_consumption",
                    "sleep_duration", "bmi", "blood_pressure", "glucose_level",
                    "cholesterol_level", "hypertension", "heart_disease",
                ]].copy()
                a_df.columns = [
                    "Date", "Risk Level", "Confidence%", "Age",
                    "Smoking History", "Physical Activity", "Alcohol Use",
                    "Sleep (hrs)", "BMI (Weight Index)", "Blood Pressure",
                    "Glucose", "Cholesterol", "Hypertension", "Heart Disease",
                ]
                st.dataframe(a_df, use_container_width=True, hide_index=True)
            else:
                st.info("This patient has not completed any risk assessment yet.")

            st.markdown("**📞 Doctor-Contact Log**")
            contacts = get_patient_contacts(p["id"])
            if contacts:
                for c in contacts:
                    status = (c["status"] or "").lower()
                    ok = status in ("sent", "opened")
                    st.markdown(f"""
                    <div style="display:flex; justify-content:space-between; align-items:center;
                                background:#FAFAFA; border-radius:10px; padding:8px 14px; margin-bottom:6px;">
                        <div style="font-size:0.85em;">
                            {'✅' if ok else '❌'} <strong>{c['doctor_name'] or 'Unknown doctor'}</strong>
                            via <strong>{(c['method'] or '').capitalize()}</strong>
                            ({c['doctor_target'] or '—'}) on {str(c['created_at'])[:16]}
                        </div>
                        <span class="contact-status-badge {status}">
                            {'Successful' if ok else 'Failed'}
                        </span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("This patient has not attempted to contact a doctor yet.")

    # ── Export ───────────────────────────────────────────────
    st.markdown('<div class="section-hdr">⬇️ Export Patient Registry</div>', unsafe_allow_html=True)
    df = pd.DataFrame(filtered)
    if not df.empty:
        export_cols = ["full_name", "email", "phone", "gender", "age",
                       "latest_risk", "latest_confidence",
                       "total_assessments", "latest_assessment_date",
                       "contacted_doctor", "contact_doctor_name", "contact_method", "contact_status"]
        export_cols = [c for c in export_cols if c in df.columns]
        export_df = df[export_cols].copy()
        export_df.columns = [c.replace("_", " ").title() for c in export_cols]
        render_export_section(
            export_df,
            csv_filename="patient_registry.csv",
            pdf_title="Patient Registry — Doctor Dashboard",
            pdf_subtitle=f"Exported by Dr. {user['full_name']}",
            key_prefix="doctor_registry_export",
        )
