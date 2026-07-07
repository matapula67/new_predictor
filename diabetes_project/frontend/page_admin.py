"""
frontend/page_admin.py
======================
Admin Analytics Dashboard — HTML+CSS KPI cards + Streamlit charts.
"""

import streamlit as st
import pandas as pd
from database.db_manager import get_statistics, get_all_predictions
from utils.export_widget import render_export_section

ADMIN_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.admin-wrap * { box-sizing:border-box; font-family:'Inter',sans-serif; }

.admin-header {
    background: linear-gradient(135deg,#1A237E,#283593,#3949AB);
    color:white; padding:32px 36px; border-radius:20px;
    text-align:center; margin-bottom:28px;
    box-shadow:0 8px 32px rgba(26,35,126,0.35);
}
.admin-header h2 { margin:0 0 6px; font-size:1.8em; font-weight:800; }

.kpi-grid {
    display:grid; grid-template-columns:repeat(5,1fr);
    gap:14px; margin-bottom:28px;
}
.kpi-card {
    background:white; border-radius:16px; padding:20px 14px;
    text-align:center; box-shadow:0 4px 20px rgba(0,0,0,0.07);
    border-bottom:4px solid; transition:transform 0.2s;
}
.kpi-card:hover { transform:translateY(-4px); }
.kpi-icon  { font-size:1.8em; margin-bottom:8px; }
.kpi-value { font-size:2em; font-weight:800; line-height:1; margin-bottom:4px; }
.kpi-label { font-size:0.78em; color:#888; font-weight:500; }

.kpi-card.blue   { border-color:#1976D2; } .kpi-card.blue   .kpi-value { color:#1976D2; }
.kpi-card.red    { border-color:#C62828; } .kpi-card.red    .kpi-value { color:#C62828; }
.kpi-card.orange { border-color:#E65100; } .kpi-card.orange .kpi-value { color:#E65100; }
.kpi-card.green  { border-color:#2E7D32; } .kpi-card.green  .kpi-value { color:#2E7D32; }
.kpi-card.purple { border-color:#6A1B9A; } .kpi-card.purple .kpi-value { color:#6A1B9A; }

.section-hdr {
    font-size:1.1em; font-weight:800; color:#1A237E;
    margin:24px 0 14px; padding-bottom:6px;
    border-bottom:2px solid #E8EAF6;
}
</style>
"""


def render_admin():
    st.markdown(ADMIN_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="admin-wrap">
      <div class="admin-header">
        <div style="font-size:2.4em;margin-bottom:10px;">⚙️</div>
        <h2>Admin Analytics Dashboard</h2>
        <p>Population-level insights, model performance, and patient analytics</p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    stats = get_statistics()
    preds = get_all_predictions()

    # ── KPI Cards ─────────────────────────────────────────────
    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card blue">
        <div class="kpi-icon">👥</div>
        <div class="kpi-value">{stats['total_patients']}</div>
        <div class="kpi-label">Total Patients</div>
      </div>
      <div class="kpi-card purple">
        <div class="kpi-icon">📋</div>
        <div class="kpi-value">{stats['total_predictions']}</div>
        <div class="kpi-label">Total Assessments</div>
      </div>
      <div class="kpi-card red">
        <div class="kpi-icon">🔴</div>
        <div class="kpi-value">{stats['high_risk']}</div>
        <div class="kpi-label">High Risk Cases</div>
      </div>
      <div class="kpi-card orange">
        <div class="kpi-icon">🟡</div>
        <div class="kpi-value">{stats['medium_risk']}</div>
        <div class="kpi-label">Medium Risk Cases</div>
      </div>
      <div class="kpi-card green">
        <div class="kpi-icon">🟢</div>
        <div class="kpi-value">{stats['low_risk']}</div>
        <div class="kpi-label">Low Risk Cases</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if not preds:
        st.info("No prediction data available yet.")
        return

    df = pd.DataFrame(preds)

    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Risk & Clinical", "👥 Demographics", "📉 Trends", "🤖 Model"
    ])

    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="section-hdr">Risk Level Distribution</div>',
                        unsafe_allow_html=True)
            st.bar_chart(df["risk_level"].value_counts(), color="#3949AB")
        with c2:
            st.markdown('<div class="section-hdr">Average Clinical Values by Risk</div>',
                        unsafe_allow_html=True)
            if {"bmi","glucose_level","blood_pressure"}.issubset(df.columns):
                avg_df = (df.groupby("risk_level")[["bmi","glucose_level","blood_pressure"]]
                          .mean().round(1))
                st.dataframe(avg_df, use_container_width=True)

    with tab2:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="section-hdr">Gender Distribution</div>',
                        unsafe_allow_html=True)
            if "gender" in df.columns:
                st.bar_chart(df["gender"].value_counts(), color="#8E24AA")
        with c2:
            st.markdown('<div class="section-hdr">Age Distribution</div>',
                        unsafe_allow_html=True)
            if "age" in df.columns:
                bins = pd.cut(df["age"].dropna(), bins=[18,30,45,60,75,100],
                              labels=["18-30","31-45","46-60","61-75","75+"])
                st.bar_chart(bins.value_counts().sort_index(), color="#1976D2")
        c3, c4 = st.columns(2)
        with c3:
            st.markdown('<div class="section-hdr">Smoking Status</div>',
                        unsafe_allow_html=True)
            if "smoking_status" in df.columns:
                st.bar_chart(df["smoking_status"].value_counts(), color="#EF5350")
        with c4:
            st.markdown('<div class="section-hdr">Physical Activity</div>',
                        unsafe_allow_html=True)
            if "physical_activity" in df.columns:
                st.bar_chart(df["physical_activity"].value_counts(), color="#43A047")

    with tab3:
        if "prediction_date" in df.columns:
            df["date"] = pd.to_datetime(df["prediction_date"]).dt.date
            st.markdown('<div class="section-hdr">Daily Assessment Volume</div>',
                        unsafe_allow_html=True)
            st.line_chart(df.groupby("date").size().rename("assessments"),
                          color="#3949AB")
            st.markdown('<div class="section-hdr">Average Glucose Trend</div>',
                        unsafe_allow_html=True)
            st.line_chart(df.groupby("date")["glucose_level"].mean().rename("avg_glucose"),
                          color="#EF5350")

    with tab4:
        from models.ml_pipeline import get_model_meta
        meta = get_model_meta()
        if meta:
            st.markdown(f'<div class="section-hdr">Best Model: {meta.get("best_model","—")}</div>',
                        unsafe_allow_html=True)
            col_a, col_b = st.columns(2)
            col_a.metric("Best F1-Score", f"{meta.get('best_f1',0):.4f}")
            col_b.metric("Model Type", meta.get("best_model","—"))

            metrics = meta.get("metrics", {})
            if metrics:
                st.markdown('<div class="section-hdr">All Model Metrics Comparison</div>',
                            unsafe_allow_html=True)
                mdf = pd.DataFrame(metrics).T
                st.dataframe(mdf.style.highlight_max(axis=0, color="#C8E6C9"),
                             use_container_width=True)

            fi = meta.get("feature_importance", {})
            if fi:
                st.markdown('<div class="section-hdr">Feature Importance (Top Predictors)</div>',
                            unsafe_allow_html=True)
                fi_s = pd.Series(fi).sort_values(ascending=False)
                fi_s.index = [i.replace("_enc","").replace("_"," ").title() for i in fi_s.index]
                st.bar_chart(fi_s, color="#43A047")
        else:
            st.info("Run `python models/ml_pipeline.py` to generate model metadata.")

    # ── Records Table ─────────────────────────────────────────
    st.markdown('<div class="section-hdr">📋 All Patient Records</div>',
                unsafe_allow_html=True)
    show_cols = [c for c in
                 ["full_name","email","risk_level","bmi","glucose_level",
                  "blood_pressure","confidence","prediction_date"]
                 if c in df.columns]
    display = df[show_cols].copy()
    display.columns = [c.replace("_"," ").title() for c in show_cols]
    st.dataframe(display, use_container_width=True, hide_index=True)

    render_export_section(
        display,
        csv_filename="all_patient_records.csv",
        pdf_title="All Patient Records — Admin Export",
        key_prefix="admin_export",
    )
