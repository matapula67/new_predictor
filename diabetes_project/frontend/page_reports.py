"""
frontend/page_reports.py
========================
Reports & Export — HTML+CSS report card + PDF + CSV download.
"""

import streamlit as st

REP_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.rep-wrap * { box-sizing:border-box; font-family:'Inter',sans-serif; }

.rep-header {
    background: linear-gradient(135deg,#4E342E,#6D4C41,#8D6E63);
    color:white; padding:32px 36px; border-radius:20px;
    text-align:center; margin-bottom:28px;
    box-shadow:0 8px 32px rgba(78,52,46,0.3);
}
.rep-header h2 { margin:0 0 6px; font-size:1.8em; font-weight:800; }
.rep-header p  { margin:0; opacity:0.85; font-size:0.9em; }

.report-card {
    background:white; border-radius:18px; padding:28px;
    box-shadow:0 4px 24px rgba(0,0,0,0.08); margin-bottom:20px;
}
.report-section {
    font-size:0.88em; font-weight:800; color:#4E342E;
    text-transform:uppercase; letter-spacing:0.5px;
    padding-bottom:8px; margin-bottom:16px;
    border-bottom:2px solid #EFEBE9;
}
.include-item {
    display:flex; align-items:center; gap:10px;
    padding:8px 0; font-size:0.88em; color:#333;
    border-bottom:1px solid #F5F5F5;
}
.include-item:last-child { border-bottom:none; }
.check { color:#2E7D32; font-size:1.1em; }

.risk-badge-report {
    padding:12px 28px; border-radius:30px;
    font-weight:800; font-size:1.1em; display:inline-block;
}
.tip-box {
    background:#FFF8E1; border:1px solid #FFE082;
    border-radius:12px; padding:16px; font-size:0.85em;
    color:#E65100; margin-top:12px; line-height:1.6;
}
</style>
"""


def render_reports():
    st.markdown(REP_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="rep-wrap">
      <div class="rep-header">
        <div style="font-size:2.4em;margin-bottom:10px;">📄</div>
        <h2>Reports & Export</h2>
        <p>Download your diabetes risk assessment report in PDF or CSV format</p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    user   = st.session_state.get("user")
    result = st.session_state.get("latest_result")
    data   = st.session_state.get("latest_patient_data")
    shap   = st.session_state.get("latest_shap")

    # ── CSV History Export (shown first — CSV option always on top) ──
    if user:
        st.markdown('<div class="report-card">', unsafe_allow_html=True)
        st.markdown('<div class="report-section">📊 Export Assessment History</div>',
                    unsafe_allow_html=True)

        from database.db_manager import get_patient_predictions
        predictions = get_patient_predictions(user["id"])

        if predictions:
            import pandas as pd
            from utils.export_widget import render_export_section
            hist_df = pd.DataFrame(predictions)[[
                "prediction_date","risk_level","bmi","glucose_level",
                "blood_pressure","cholesterol_level","confidence",
                "smoking_status","physical_activity","hypertension","heart_disease"
            ]]
            hist_df.columns = [
                "Date","Risk Level","BMI","Glucose","Blood Pressure","Cholesterol",
                "Confidence%","Smoking","Activity","Hypertension","Heart Disease"
            ]
            st.dataframe(hist_df, use_container_width=True, hide_index=True)
            render_export_section(
                hist_df,
                csv_filename=f"history_{user['email']}.csv",
                pdf_title="Diabetes Assessment History",
                pdf_subtitle=f"Patient: {user['full_name']}",
                key_prefix="reports_history_export",
            )
        else:
            st.info("No assessment history to export yet.")
        st.markdown('</div>', unsafe_allow_html=True)

    # ── PDF Report (rich, single-result, shown below) ─────────
    st.markdown('<div class="report-card">', unsafe_allow_html=True)
    st.markdown('<div class="report-section">📋 PDF Risk Assessment Report</div>',
                unsafe_allow_html=True)

    if result:
        risk  = result.get("risk_level","—")
        conf  = result.get("confidence",0)
        colors= {"High Risk":"#C62828","Medium Risk":"#E65100","Low Risk":"#2E7D32"}
        bgs   = {"High Risk":"#FFEBEE","Medium Risk":"#FFF8E1","Low Risk":"#E8F5E9"}
        color = colors.get(risk,"#1976D2")
        bg    = bgs.get(risk,"#F5F5F5")

        col_l, col_r = st.columns([2, 1])
        with col_l:
            st.markdown("**Your PDF report will include:**")
            items = [
                ("Patient details & assessment date"),
                ("Risk level classification (High / Medium / Low)"),
                ("Probability scores for each risk category"),
                ("AI confidence percentage"),
                ("Key risk factors — feature contributions (SHAP)"),
                ("Personalised health recommendations"),
                ("Medical disclaimer and next steps"),
            ]
            html_items = "".join(
                f'<div class="include-item"><span class="check">✅</span>{i}</div>'
                for i in items
            )
            st.markdown(f'<div>{html_items}</div>', unsafe_allow_html=True)

        with col_r:
            st.markdown(f"""
            <div style="background:{bg}; border:2px solid {color};
                        padding:24px; border-radius:16px; text-align:center;
                        margin-top:8px;">
                <div style="font-size:0.8em; color:#888; margin-bottom:8px;">LATEST RESULT</div>
                <div class="risk-badge-report" style="background:{color};color:white;">
                    {risk}
                </div>
                <div style="font-size:0.85em; color:#666; margin-top:10px;">
                    Confidence: <strong>{conf:.1f}%</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("")
        patient_info = user if user else {
            "full_name": "Anonymous Patient", "email":"—", "phone":"—",
            "gender": data.get("gender","—") if data else "—",
            "age": data.get("age","—") if data else "—",
        }

        if st.button("🖨️  Generate & Download PDF Report", use_container_width=True,
                     type="primary"):
            with st.spinner("Generating your professional PDF report..."):
                try:
                    from utils.pdf_report import generate_pdf_report
                    pdf_bytes = generate_pdf_report(patient_info, result, shap)
                    fname = f"DiabetesAssessment_Report_{patient_info.get('full_name','patient').replace(' ','_')}.pdf"
                    st.download_button(
                        label="⬇️ Click Here to Download PDF",
                        data=pdf_bytes, file_name=fname,
                        mime="application/pdf", use_container_width=True
                    )
                    st.success("✅ Report generated! Click the button above to download.")
                except Exception as e:
                    st.error(f"PDF error: {e}")
                    st.info("Install reportlab: `pip install reportlab`")

    else:
        st.markdown("""
        <div style="background:#F3E5F5; border:2px dashed #CE93D8;
                    border-radius:16px; padding:40px; text-align:center; color:#6A1B9A;">
            <div style="font-size:3em;margin-bottom:10px;">📭</div>
            <div style="font-weight:700;">No Prediction Results Yet</div>
            <div style="font-size:0.88em;margin-top:6px;">
                Complete a risk assessment first to generate your PDF report.
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🔬 Go to Prediction", use_container_width=True):
            st.session_state["page"] = "prediction"; st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    # ── Print Guide ───────────────────────────────────────────
    st.markdown("""
    <div class="tip-box">
        🖨️ <strong>How to Print Your Report:</strong><br>
        1. Download the PDF using the button above.<br>
        2. Open the file on your computer or phone.<br>
        3. Press <strong>Ctrl+P</strong> (Windows) or <strong>Cmd+P</strong> (Mac) to print.<br>
        4. You can also share it digitally with your doctor via Email or WhatsApp.
    </div>
    """, unsafe_allow_html=True)
