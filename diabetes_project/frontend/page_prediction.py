"""
frontend/page_prediction.py
===========================
Diabetes Risk Prediction — beautiful HTML+CSS form + rich result display.
"""

import streamlit as st

PRED_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.pred-wrap * { box-sizing:border-box; font-family:'Inter',sans-serif; }

.pred-header {
    background: linear-gradient(135deg, #1B5E20, #2E7D32, #43A047);
    color:white; padding:36px 40px; border-radius:20px;
    text-align:center; margin-bottom:28px;
    box-shadow:0 8px 32px rgba(27,94,32,0.3);
}
.pred-header h2 { margin:0 0 6px; font-size:1.8em; font-weight:800; }
.pred-header p  { margin:0; opacity:0.85; font-size:0.9em; }

.form-section {
    background:white; border-radius:18px; padding:24px;
    box-shadow:0 4px 24px rgba(0,0,0,0.07); margin-bottom:18px;
}
.form-section-title {
    font-size:0.88em; font-weight:800; color:#1B5E20;
    text-transform:uppercase; letter-spacing:1px;
    padding-bottom:8px; margin-bottom:16px;
    border-bottom:2px solid #E8F5E9;
}

/* Result cards */
.result-main {
    border-radius:20px; padding:36px; text-align:center;
    margin-bottom:20px;
    box-shadow:0 8px 32px rgba(0,0,0,0.12);
}
.result-main.high   { background:linear-gradient(135deg,#FFEBEE,#FFCDD2); border:3px solid #EF9A9A; }
.result-main.medium { background:linear-gradient(135deg,#FFF8E1,#FFE082); border:3px solid #FFD54F; }
.result-main.low    { background:linear-gradient(135deg,#E8F5E9,#C8E6C9); border:3px solid #A5D6A7; }
.result-emoji { font-size:3.5em; margin-bottom:10px; }
.result-level { font-size:2.4em; font-weight:900; margin-bottom:6px; }
.result-main.high   .result-level { color:#B71C1C; }
.result-main.medium .result-level { color:#E65100; }
.result-main.low    .result-level { color:#1B5E20; }
.result-conf { font-size:1em; opacity:0.75; }

.prob-card {
    border-radius:16px; padding:20px; text-align:center;
    transition:transform 0.2s;
}
.prob-card:hover { transform:translateY(-4px); }
.prob-card.high   { background:#FFEBEE; border:2px solid #EF9A9A; }
.prob-card.medium { background:#FFF8E1; border:2px solid #FFE082; }
.prob-card.low    { background:#E8F5E9; border:2px solid #A5D6A7; }
.prob-pct  { font-size:2em; font-weight:800; }
.prob-card.high   .prob-pct { color:#C62828; }
.prob-card.medium .prob-pct { color:#E65100; }
.prob-card.low    .prob-pct { color:#2E7D32; }
.prob-label { font-size:0.82em; font-weight:600; margin-top:4px; color:#555; }

.rec-card {
    background:#F0FDF4; border-left:4px solid #43A047;
    padding:12px 16px; border-radius:0 12px 12px 0;
    font-size:0.88em; color:#1A1A1A; margin-bottom:8px;
    line-height:1.5;
}
</style>
"""


def render_prediction():
    st.markdown(PRED_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="pred-wrap">
      <div class="pred-header">
        <div style="font-size:2.5em;margin-bottom:10px;">🔬</div>
        <h2>Diabetes Risk Assessment</h2>
        <p>Enter your health details below — our AI model analyses 12 risk factors
           to classify your diabetes risk level</p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ══ FORM ══════════════════════════════════════════════════
    with st.form("prediction_form"):

        # — Demographic —
        st.markdown('<div class="form-section">', unsafe_allow_html=True)
        st.markdown('<div class="form-section-title">👤 Demographic Information</div>',
                    unsafe_allow_html=True)
        d1, d2 = st.columns(2)
        with d1:
            st.markdown("**Age (years)**")
            age = st.slider("Age", 18, 100, 45, label_visibility="collapsed")
        with d2:
            st.markdown("**Gender**")
            gender = st.selectbox("Gender", ["Male","Female","Other"],
                                  label_visibility="collapsed")
        st.markdown('</div>', unsafe_allow_html=True)

        # — Lifestyle —
        st.markdown('<div class="form-section">', unsafe_allow_html=True)
        st.markdown('<div class="form-section-title">🏃 Lifestyle Information</div>',
                    unsafe_allow_html=True)
        l1, l2, l3, l4 = st.columns(4)
        with l1:
            st.markdown("**Smoking Status**")
            smoking = st.selectbox("Smoking", ["Never","Former","Current"],
                                   label_visibility="collapsed")
        with l2:
            st.markdown("**Physical Activity**")
            activity = st.selectbox("Activity", ["High","Moderate","Low"],
                                    label_visibility="collapsed")
        with l3:
            st.markdown("**Alcohol Consumption**")
            alcohol = st.selectbox("Alcohol", ["None","Moderate","Heavy"],
                                   label_visibility="collapsed")
        with l4:
            st.markdown("**Sleep Duration (hrs)**")
            sleep = st.slider("Sleep", 3.0, 12.0, 7.0, 0.5,
                              label_visibility="collapsed")
        st.markdown('</div>', unsafe_allow_html=True)

        # — Clinical —
        st.markdown('<div class="form-section">', unsafe_allow_html=True)
        st.markdown('<div class="form-section-title">🩺 Clinical Information</div>',
                    unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown("**BMI (kg/m²)**")
            bmi = st.number_input("BMI", 10.0, 60.0, 25.0, 0.1,
                                  label_visibility="collapsed")
        with c2:
            st.markdown("**Blood Pressure (mmHg)**")
            bp = st.number_input("BP", 40, 200, 80,
                                 label_visibility="collapsed")
        with c3:
            st.markdown("**Glucose Level (mg/dL)**")
            glucose = st.number_input("Glucose", 50.0, 400.0, 100.0, 0.5,
                                      label_visibility="collapsed")
        with c4:
            st.markdown("**Cholesterol (mg/dL)**")
            chol = st.number_input("Cholesterol", 80.0, 400.0, 180.0, 1.0,
                                   label_visibility="collapsed")
        cx1, cx2 = st.columns(2)
        with cx1:
            st.markdown("**Heart Disease?**")
            heart = st.radio("Heart Disease", ["No","Yes"],
                             horizontal=True, label_visibility="collapsed")
        with cx2:
            st.markdown("**Hypertension?**")
            hypert = st.radio("Hypertension", ["No","Yes"],
                              horizontal=True, label_visibility="collapsed")
        st.markdown('</div>', unsafe_allow_html=True)

        submitted = st.form_submit_button(
            "🚀  Analyse My Diabetes Risk", use_container_width=True, type="primary"
        )

    # ══ PREDICTION RESULT ═════════════════════════════════════
    if submitted:
        patient_data = {
            "age": age, "gender": gender,
            "smoking_status": smoking, "physical_activity": activity,
            "alcohol_consumption": alcohol, "sleep_duration": sleep,
            "bmi": bmi, "blood_pressure": bp,
            "glucose_level": glucose, "cholesterol_level": chol,
            "heart_disease": 1 if heart=="Yes" else 0,
            "hypertension": 1 if hypert=="Yes" else 0,
        }

        with st.spinner("🤖 AI model is analysing your health data..."):
            try:
                from models.ml_pipeline import predict, get_shap_values
                result = predict(patient_data)
                shap   = get_shap_values(patient_data)

                user = st.session_state.get("user")
                if user:
                    from database.db_manager import save_prediction
                    save_prediction(user["id"], patient_data, result)
                st.session_state["latest_result"]       = result
                st.session_state["latest_patient_data"] = patient_data
                st.session_state["latest_shap"]         = shap

            except Exception as e:
                st.error(f"Prediction error: {e}")
                return

        risk  = result["risk_level"]
        emoji = {"High Risk":"🔴","Medium Risk":"🟡","Low Risk":"🟢"}.get(risk,"⚪")
        cls   = {"High Risk":"high","Medium Risk":"medium","Low Risk":"low"}.get(risk,"low")

        st.markdown("---")
        st.markdown("## 📊 Your Prediction Results")

        # ── Risk Badge ────────────────────────────────────────
        st.markdown(f"""
        <div class="result-main {cls}">
            <div class="result-emoji">{emoji}</div>
            <div class="result-level">{risk}</div>
            <div class="result-conf">
                AI Confidence: <strong>{result['confidence']:.1f}%</strong>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Probability Cards ─────────────────────────────────
        st.markdown("### 📈 Risk Probability Breakdown")
        p1, p2, p3 = st.columns(3)
        with p1:
            st.markdown(f"""
            <div class="prob-card high">
                <div class="prob-pct">{result['high_prob']:.1f}%</div>
                <div class="prob-label">🔴 High Risk</div>
            </div>""", unsafe_allow_html=True)
        with p2:
            st.markdown(f"""
            <div class="prob-card medium">
                <div class="prob-pct">{result['medium_prob']:.1f}%</div>
                <div class="prob-label">🟡 Medium Risk</div>
            </div>""", unsafe_allow_html=True)
        with p3:
            st.markdown(f"""
            <div class="prob-card low">
                <div class="prob-pct">{result['low_prob']:.1f}%</div>
                <div class="prob-label">🟢 Low Risk</div>
            </div>""", unsafe_allow_html=True)

        # ── SHAP Bar Chart ────────────────────────────────────
        import pandas as pd
        st.markdown("### 🧠 AI Explanation — Key Risk Factors")
        shap_df = pd.DataFrame(
            sorted(shap.items(), key=lambda x: x[1], reverse=True),
            columns=["Feature","Contribution (%)"]
        )
        shap_df["Feature"] = (shap_df["Feature"]
            .str.replace("_enc","").str.replace("_"," ").str.title())
        st.bar_chart(shap_df.set_index("Feature"), color="#1976D2")

        # ── Recommendations ───────────────────────────────────
        st.markdown("### 💊 Personalised Health Recommendations")
        recs = result.get("recommendations","").split("\n")
        for r in recs:
            if r.strip():
                st.markdown(f'<div class="rec-card">{r.strip()}</div>',
                            unsafe_allow_html=True)

        # ── Action Buttons ────────────────────────────────────
        st.markdown("---")
        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("📄 Download PDF Report", use_container_width=True):
                st.session_state["page"] = "reports"; st.rerun()
        with b2:
            if st.button("👨‍⚕️ Contact a Doctor", use_container_width=True):
                st.session_state["page"] = "doctor"; st.rerun()
        with b3:
            if st.button("📈 View My History", use_container_width=True):
                st.session_state["page"] = "history"; st.rerun()

        if not st.session_state.get("user"):
            st.markdown("""
            <div style="background:#E3F2FD; border:1px solid #90CAF9;
                        padding:14px 18px; border-radius:12px; font-size:0.88em;
                        color:#1565C0; margin-top:12px;">
                💡 <strong>Tip:</strong> Login or register to save your results
                and track your health over time!
            </div>
            """, unsafe_allow_html=True)
