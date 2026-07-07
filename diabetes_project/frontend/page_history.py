"""
frontend/page_history.py
========================
Health History & Trends — HTML+CSS insight cards + Streamlit charts.
"""

import streamlit as st
import pandas as pd
from database.db_manager import get_patient_predictions
from utils.export_widget import render_export_section

HIST_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.hist-wrap * { box-sizing:border-box; font-family:'Inter',sans-serif; }

.hist-header {
    background: linear-gradient(135deg,#4A148C,#6A1B9A,#8E24AA);
    color:white; padding:32px 36px; border-radius:20px;
    margin-bottom:24px; box-shadow:0 8px 32px rgba(74,20,140,0.3);
    text-align:center;
}
.hist-header h2 { margin:0 0 6px; font-size:1.8em; font-weight:800; }
.hist-header p  { margin:0; opacity:0.85; font-size:0.9em; }

.insight-card {
    border-radius:16px; padding:16px 20px;
    margin-bottom:10px; font-size:0.9em; line-height:1.5;
    border-left:5px solid;
}
.insight-card.good    { background:#E8F5E9; border-color:#43A047; color:#1B5E20; }
.insight-card.warn    { background:#FFF8E1; border-color:#FFA726; color:#E65100; }
.insight-card.danger  { background:#FFEBEE; border-color:#EF5350; color:#B71C1C; }
.insight-card.info    { background:#E3F2FD; border-color:#42A5F5; color:#1565C0; }
.insight-icon  { font-size:1.3em; margin-right:6px; }

.empty-state {
    background:#F3E5F5; border:2px dashed #CE93D8;
    border-radius:20px; padding:50px; text-align:center; color:#6A1B9A;
}
</style>
"""


def render_history():
    user = st.session_state.get("user")
    if not user:
        st.error("Please login to view your history.")
        return

    st.markdown(HIST_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="hist-wrap">
      <div class="hist-header">
        <div style="font-size:2.4em;margin-bottom:10px;">📈</div>
        <h2>Health History & Trends</h2>
        <p>Track how your diabetes risk and clinical indicators evolve over time</p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    predictions = get_patient_predictions(user["id"])

    if not predictions:
        st.markdown("""
        <div class="empty-state">
            <div style="font-size:3em;margin-bottom:12px;">📭</div>
            <div style="font-weight:700;font-size:1.1em;">No Assessment History Yet</div>
            <div style="font-size:0.88em;margin-top:6px;">
                Complete your first risk prediction to start tracking your health journey.
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🔬 Go to Prediction", use_container_width=True):
            st.session_state["page"] = "prediction"; st.rerun()
        return

    df = pd.DataFrame(predictions)
    df["prediction_date"] = pd.to_datetime(df["prediction_date"])
    df = df.sort_values("prediction_date")

    latest = predictions[0]
    oldest = predictions[-1]

    # ── Summary Metrics ───────────────────────────────────────
    st.markdown("### 📊 Health Summary")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Assessments", len(predictions))
    c2.metric("Latest Risk", latest["risk_level"])
    bmi_delta = round(latest['bmi'] - oldest['bmi'], 1) if len(predictions) > 1 else None
    glu_delta = round(latest['glucose_level'] - oldest['glucose_level'], 0) if len(predictions) > 1 else None
    c3.metric("Latest BMI", f"{latest['bmi']:.1f}",
              delta=f"{bmi_delta:+.1f}" if bmi_delta is not None else None)
    c4.metric("Latest Glucose", f"{latest['glucose_level']:.0f} mg/dL",
              delta=f"{glu_delta:+.0f}" if glu_delta is not None else None)

    # ── Charts ────────────────────────────────────────────────
    if len(df) > 1:
        st.markdown("### 📉 Trend Analysis")
        tab1, tab2, tab3, tab4 = st.tabs([
            "📊 BMI", "🩸 Glucose", "💓 Blood Pressure", "⚠️ Risk Level"
        ])
        with tab1:
            st.markdown("#### BMI Over Time")
            st.line_chart(df.set_index("prediction_date")[["bmi"]], color="#1976D2")
        with tab2:
            st.markdown("#### Blood Glucose Over Time")
            st.line_chart(df.set_index("prediction_date")[["glucose_level"]], color="#EF5350")
        with tab3:
            st.markdown("#### Blood Pressure Over Time")
            st.line_chart(df.set_index("prediction_date")[["blood_pressure"]], color="#FFA726")
        with tab4:
            risk_map = {"Low Risk": 1, "Medium Risk": 2, "High Risk": 3}
            df["risk_num"] = df["risk_level"].map(risk_map)
            st.line_chart(df.set_index("prediction_date")[["risk_num"]], color="#8E24AA")
            st.caption("1 = Low Risk · 2 = Medium Risk · 3 = High Risk")
    else:
        st.info("📊 Complete more assessments over time to unlock trend charts.")

    # ── AI Insights ───────────────────────────────────────────
    st.markdown("### 💡 AI Health Insights")
    if len(predictions) >= 2:
        p_new, p_old = predictions[0], predictions[-1]
        risk_map = {"Low Risk": 1, "Medium Risk": 2, "High Risk": 3}

        r_new = risk_map.get(p_new["risk_level"], 2)
        r_old = risk_map.get(p_old["risk_level"], 2)

        if r_new < r_old:
            st.markdown('<div class="insight-card good"><span class="insight-icon">✅</span>'
                        'Your overall diabetes risk has <strong>improved</strong> since your last assessment! '
                        'Keep up your healthy habits.</div>', unsafe_allow_html=True)
        elif r_new > r_old:
            st.markdown('<div class="insight-card danger"><span class="insight-icon">🚨</span>'
                        'Your diabetes risk has <strong>increased</strong>. '
                        'Consult a healthcare specialist as soon as possible.</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="insight-card info"><span class="insight-icon">ℹ️</span>'
                        'Your risk level is <strong>stable</strong>. '
                        'Continue your current health practices.</div>', unsafe_allow_html=True)

        if p_new["bmi"] < p_old["bmi"]:
            st.markdown(f'<div class="insight-card good"><span class="insight-icon">✅</span>'
                        f'Your BMI improved from {p_old["bmi"]:.1f} to {p_new["bmi"]:.1f}.</div>',
                        unsafe_allow_html=True)
        if float(p_new["glucose_level"]) > 140:
            st.markdown('<div class="insight-card warn"><span class="insight-icon">⚠️</span>'
                        'Glucose level above 140 mg/dL. Please seek medical consultation.</div>',
                        unsafe_allow_html=True)
        if p_new["risk_level"] == "High Risk":
            st.markdown('<div class="insight-card danger"><span class="insight-icon">🏥</span>'
                        'You are classified as <strong>HIGH RISK</strong>. '
                        'Visit a healthcare provider urgently.</div>', unsafe_allow_html=True)
    else:
        st.info("Complete more than one assessment to unlock personalised trend insights.")

    # ── Full History Table ────────────────────────────────────
    st.markdown("### 📋 Full Assessment Record")
    display_df = df[["prediction_date","risk_level","bmi","glucose_level",
                      "blood_pressure","cholesterol_level","confidence"]].copy()
    display_df["prediction_date"] = display_df["prediction_date"].dt.strftime("%d %b %Y %H:%M")
    display_df = display_df.iloc[::-1]
    display_df.columns = ["Date","Risk Level","BMI","Glucose","BP","Cholesterol","Confidence%"]
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    render_export_section(
        display_df,
        csv_filename=f"history_{user['email']}.csv",
        pdf_title="Diabetes Assessment History",
        pdf_subtitle=f"Patient: {user['full_name']}",
        key_prefix="history_export",
    )
