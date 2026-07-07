"""
frontend/page_home.py
=====================
Home Page — Full custom HTML + CSS inside Streamlit.
Beautiful, professional, healthcare-themed landing page.
"""

import streamlit as st


def render_home():
    # Note: total-patients / model-accuracy / high-risk / assessments-done
    # widgets were intentionally removed from this page per project requirements.

    # ── Full Page HTML ────────────────────────────────────────
    st.markdown(f"""
    <style>
    /* ── Reset & Base ──────────────────────────────────── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

    .home-wrap * {{ box-sizing: border-box; font-family: 'Inter', sans-serif; }}

    /* ── Hero ─────────────────────────────────────────── */
    .hero {{
        background: linear-gradient(135deg, #0D47A1 0%, #1565C0 40%, #1976D2 70%, #42A5F5 100%);
        padding: 70px 40px 60px;
        border-radius: 24px;
        text-align: center;
        color: white;
        position: relative;
        overflow: hidden;
        margin-bottom: 32px;
        box-shadow: 0 20px 60px rgba(13,71,161,0.35);
    }}
    .hero::before {{
        content: '';
        position: absolute; top: -60px; right: -60px;
        width: 300px; height: 300px;
        background: rgba(255,255,255,0.06);
        border-radius: 50%;
    }}
    .hero::after {{
        content: '';
        position: absolute; bottom: -80px; left: -40px;
        width: 250px; height: 250px;
        background: rgba(255,255,255,0.04);
        border-radius: 50%;
    }}
    .hero-icon {{ font-size: 64px; margin-bottom: 16px; }}
    .hero h1 {{
        font-size: 2.8em; font-weight: 900;
        margin: 0 0 16px; letter-spacing: -1.5px;
        line-height: 1.15;
    }}
    .hero p {{
        font-size: 1.15em; opacity: 0.88;
        max-width: 640px; margin: 0 auto 32px;
        line-height: 1.7;
    }}
    .hero-btns {{ display: flex; gap: 14px; justify-content: center; flex-wrap: wrap; }}
    .btn-primary {{
        background: white; color: #1565C0;
        padding: 13px 32px; border-radius: 50px;
        font-weight: 700; font-size: 0.95em;
        text-decoration: none; border: none; cursor: pointer;
        box-shadow: 0 4px 20px rgba(0,0,0,0.2);
        transition: all 0.25s;
        display: inline-block;
    }}
    .btn-primary:hover {{ transform: translateY(-3px); box-shadow: 0 8px 28px rgba(0,0,0,0.25); }}
    .btn-outline {{
        background: transparent; color: white;
        padding: 12px 28px; border-radius: 50px;
        font-weight: 600; font-size: 0.95em;
        text-decoration: none;
        border: 2px solid rgba(255,255,255,0.6);
        cursor: pointer; transition: all 0.25s;
        display: inline-block;
    }}
    .btn-outline:hover {{ background: rgba(255,255,255,0.15); border-color: white; }}

    /* ── Stats ─────────────────────────────────────────── */
    .stats-row {{
        display: grid; grid-template-columns: repeat(4, 1fr);
        gap: 16px; margin-bottom: 36px;
    }}
    .stat-card {{
        background: white; padding: 24px 16px;
        border-radius: 18px; text-align: center;
        box-shadow: 0 4px 24px rgba(0,0,0,0.07);
        border-bottom: 4px solid;
        transition: transform 0.2s;
    }}
    .stat-card:hover {{ transform: translateY(-4px); }}
    .stat-card.blue  {{ border-color: #1976D2; }}
    .stat-card.green {{ border-color: #2E7D32; }}
    .stat-card.red   {{ border-color: #C62828; }}
    .stat-card.orange{{ border-color: #E65100; }}
    .stat-icon  {{ font-size: 2em; margin-bottom: 8px; }}
    .stat-value {{
        font-size: 2.2em; font-weight: 800;
        line-height: 1; margin-bottom: 4px;
    }}
    .stat-card.blue   .stat-value {{ color: #1976D2; }}
    .stat-card.green  .stat-value {{ color: #2E7D32; }}
    .stat-card.red    .stat-value {{ color: #C62828; }}
    .stat-card.orange .stat-value {{ color: #E65100; }}
    .stat-label {{ font-size: 0.82em; color: #888; font-weight: 500; }}

    /* ── Section Title ────────────────────────────────── */
    .section-title {{
        font-size: 1.6em; font-weight: 800; color: #0D47A1;
        margin: 0 0 6px; letter-spacing: -0.5px;
    }}
    .section-sub {{
        font-size: 0.92em; color: #666; margin-bottom: 24px;
    }}

    /* ── Feature Cards ─────────────────────────────────── */
    .features-grid {{
        display: grid; grid-template-columns: repeat(4, 1fr);
        gap: 16px; margin-bottom: 36px;
    }}
    .feat-card {{
        background: white; padding: 22px 18px;
        border-radius: 18px;
        box-shadow: 0 2px 16px rgba(0,0,0,0.07);
        border-top: 4px solid #1976D2;
        transition: all 0.25s;
    }}
    .feat-card:hover {{
        transform: translateY(-5px);
        box-shadow: 0 10px 32px rgba(25,118,210,0.18);
    }}
    .feat-icon  {{ font-size: 2.2em; margin-bottom: 10px; }}
    .feat-title {{ font-weight: 700; color: #0D47A1; font-size: 0.95em; margin-bottom: 6px; }}
    .feat-desc  {{ font-size: 0.82em; color: #666; line-height: 1.5; }}

    /* ── How It Works ──────────────────────────────────── */
    .steps-row {{
        display: grid; grid-template-columns: repeat(4, 1fr);
        gap: 20px; margin-bottom: 36px; position: relative;
    }}
    .step-card {{
        background: white; padding: 28px 20px;
        border-radius: 18px; text-align: center;
        box-shadow: 0 2px 16px rgba(0,0,0,0.07);
    }}
    .step-num {{
        width: 48px; height: 48px; border-radius: 50%;
        background: linear-gradient(135deg, #1565C0, #42A5F5);
        color: white; font-size: 1.3em; font-weight: 800;
        display: flex; align-items: center; justify-content: center;
        margin: 0 auto 12px;
    }}
    .step-title {{ font-weight: 700; color: #0D47A1; margin-bottom: 6px; }}
    .step-desc  {{ font-size: 0.82em; color: #666; line-height: 1.5; }}

    /* ── Awareness Cards ───────────────────────────────── */
    .awareness-grid {{
        display: grid; grid-template-columns: repeat(4, 1fr);
        gap: 16px; margin-bottom: 36px;
    }}
    .aware-card {{
        background: linear-gradient(145deg, #E3F2FD, #F1F8E9);
        padding: 22px 18px; border-radius: 18px;
        border: 1px solid #BBDEFB;
        transition: transform 0.2s;
    }}
    .aware-card:hover {{ transform: translateY(-3px); }}
    .aware-icon  {{ font-size: 2em; margin-bottom: 10px; }}
    .aware-title {{ font-weight: 700; color: #0D47A1; margin-bottom: 10px; font-size: 0.95em; }}
    .aware-list  {{ padding-left: 16px; margin: 0; }}
    .aware-list li {{ font-size: 0.82em; color: #444; margin-bottom: 4px; line-height: 1.5; }}

    /* ── Risk Levels ───────────────────────────────────── */
    .risk-row {{
        display: grid; grid-template-columns: repeat(3, 1fr);
        gap: 16px; margin-bottom: 36px;
    }}
    .risk-card {{
        padding: 24px; border-radius: 18px; text-align: center;
    }}
    .risk-card.high   {{ background: #FFEBEE; border: 2px solid #EF9A9A; }}
    .risk-card.medium {{ background: #FFF8E1; border: 2px solid #FFE082; }}
    .risk-card.low    {{ background: #E8F5E9; border: 2px solid #A5D6A7; }}
    .risk-badge {{
        display: inline-block; padding: 6px 20px; border-radius: 20px;
        font-weight: 700; font-size: 1em; margin-bottom: 10px;
    }}
    .risk-card.high   .risk-badge {{ background: #EF9A9A; color: #B71C1C; }}
    .risk-card.medium .risk-badge {{ background: #FFE082; color: #E65100; }}
    .risk-card.low    .risk-badge {{ background: #A5D6A7; color: #1B5E20; }}
    .risk-desc {{ font-size: 0.85em; color: #555; line-height: 1.6; }}

    /* ── Footer ────────────────────────────────────────── */
    .footer {{
        background: linear-gradient(135deg, #0D47A1, #1565C0);
        color: white; padding: 40px;
        border-radius: 20px; text-align: center;
    }}
    .footer-logo   {{ font-size: 1.6em; font-weight: 800; margin-bottom: 12px; }}
    .footer-links  {{ display: flex; gap: 30px; justify-content: center; flex-wrap: wrap;
                      margin-bottom: 16px; font-size: 0.88em; opacity: 0.85; }}
    .footer-copy   {{ font-size: 0.78em; opacity: 0.65; margin-top: 12px; }}
    </style>

    <div class="home-wrap">

      <!-- ── HERO ── -->
      <div class="hero">
        <div class="hero-icon">🏥</div>
        <h1>AI-Based Diabetes Risk<br>Prediction System</h1>
        <p>An intelligent healthcare platform for predicting diabetes risk levels
           using advanced machine learning and patient analytics.
           Early detection saves lives.</p>
        <div class="hero-btns">
          <a class="btn-primary" href="?page=auth">🚀 Get Started</a>
          <a class="btn-outline" href="?page=prediction">🔬 Try Prediction</a>
        </div>
      </div>

      <!-- ── FEATURES ── -->
      <div class="section-title">✨ System Features</div>
      <div class="section-sub">Everything you need for intelligent diabetes risk management</div>
      <div class="features-grid">
        <div class="feat-card">
          <div class="feat-icon">🤖</div>
          <div class="feat-title">AI Risk Prediction</div>
          <div class="feat-desc">Random Forest & XGBoost deliver 93%+ accuracy on multi-class risk classification.</div>
        </div>
        <div class="feat-card">
          <div class="feat-icon">⚡</div>
          <div class="feat-title">Real-Time Analysis</div>
          <div class="feat-desc">Instant predictions the moment you submit your health data.</div>
        </div>
        <div class="feat-card">
          <div class="feat-icon">📁</div>
          <div class="feat-title">History Tracking</div>
          <div class="feat-desc">Every assessment stored and compared — watch your health evolve.</div>
        </div>
        <div class="feat-card">
          <div class="feat-icon">👨‍⚕️</div>
          <div class="feat-title">Doctor Consultation</div>
          <div class="feat-desc">Connect directly with specialists via WhatsApp & Email in one click.</div>
        </div>
        <div class="feat-card">
          <div class="feat-icon">💡</div>
          <div class="feat-title">Explainable AI</div>
          <div class="feat-desc">SHAP values reveal exactly which health factors drove your risk score.</div>
        </div>
        <div class="feat-card">
          <div class="feat-icon">💊</div>
          <div class="feat-title">Smart Recommendations</div>
          <div class="feat-desc">Personalised health guidance tailored to your unique risk profile.</div>
        </div>
        <div class="feat-card">
          <div class="feat-icon">🔒</div>
          <div class="feat-title">Secure Auth</div>
          <div class="feat-desc">JWT tokens + salted password hashing keep your data protected.</div>
        </div>
        <div class="feat-card">
          <div class="feat-icon">📈</div>
          <div class="feat-title">Analytics Dashboard</div>
          <div class="feat-desc">Admin panel with population-level charts, trends, and model metrics.</div>
        </div>
      </div>

      <!-- ── HOW IT WORKS ── -->
      <div class="section-title">🔄 How It Works</div>
      <div class="section-sub">Four simple steps from input to insight</div>
      <div class="steps-row">
        <div class="step-card">
          <div class="step-num">1</div>
          <div class="step-title">Register & Login</div>
          <div class="step-desc">Create your secure patient account in under 2 minutes.</div>
        </div>
        <div class="step-card">
          <div class="step-num">2</div>
          <div class="step-title">Enter Health Data</div>
          <div class="step-desc">Fill in demographic, lifestyle, and clinical information.</div>
        </div>
        <div class="step-card">
          <div class="step-num">3</div>
          <div class="step-title">AI Analyses</div>
          <div class="step-desc">Our ML model processes 12 risk factors in real time.</div>
        </div>
        <div class="step-card">
          <div class="step-num">4</div>
          <div class="step-title">Get Your Report</div>
          <div class="step-desc">Receive risk level, explanation, and personalised advice.</div>
        </div>
      </div>

      <!-- ── RISK LEVELS ── -->
      <div class="section-title">🎨 Risk Classification</div>
      <div class="section-sub">The system classifies every patient into one of three evidence-based risk levels</div>
      <div class="risk-row">
        <div class="risk-card high">
          <div class="risk-badge">🔴 High Risk</div>
          <div class="risk-desc">Requires immediate medical attention. Blood glucose significantly elevated, multiple risk factors active. Specialist referral strongly recommended.</div>
        </div>
        <div class="risk-card medium">
          <div class="risk-badge">🟡 Medium Risk</div>
          <div class="risk-desc">Elevated risk requiring lifestyle changes and medical monitoring. Schedule a consultation and increase physical activity.</div>
        </div>
        <div class="risk-card low">
          <div class="risk-badge">🟢 Low Risk</div>
          <div class="risk-desc">Current health indicators are within healthy range. Maintain your lifestyle and attend annual health checkups.</div>
        </div>
      </div>

      <!-- ── AWARENESS ── -->
      <div class="section-title">🩺 Diabetes Prevention Tips</div>
      <div class="section-sub">Evidence-based lifestyle guidance to reduce your risk</div>
      <div class="awareness-grid">
        <div class="aware-card">
          <div class="aware-icon">🥗</div>
          <div class="aware-title">Healthy Diet</div>
          <ul class="aware-list">
            <li>Limit sugar and refined carbs</li>
            <li>Eat more vegetables & legumes</li>
            <li>Choose whole grains over white rice</li>
            <li>Reduce processed and fatty foods</li>
          </ul>
        </div>
        <div class="aware-card">
          <div class="aware-icon">🏃</div>
          <div class="aware-title">Exercise Daily</div>
          <ul class="aware-list">
            <li>30 min moderate activity per day</li>
            <li>Walking, cycling, or swimming</li>
            <li>Reduce sedentary screen time</li>
            <li>Strength training 2× per week</li>
          </ul>
        </div>
        <div class="aware-card">
          <div class="aware-icon">🩸</div>
          <div class="aware-title">Monitor Health</div>
          <ul class="aware-list">
            <li>Check blood glucose regularly</li>
            <li>Know your BMI and blood pressure</li>
            <li>Annual HbA1c laboratory test</li>
            <li>Schedule regular checkups</li>
          </ul>
        </div>
        <div class="aware-card">
          <div class="aware-icon">😴</div>
          <div class="aware-title">Lifestyle Balance</div>
          <ul class="aware-list">
            <li>Sleep 7–9 hours per night</li>
            <li>Manage stress with mindfulness</li>
            <li>Quit smoking if applicable</li>
            <li>Limit alcohol consumption</li>
          </ul>
        </div>
      </div>

      <!-- ── FOOTER ── -->
      <div class="footer">
        <div class="footer-logo">🏥 Diabetes Assessment</div>
        <div class="footer-links">
          <span>📧 projectgroup17@gmail.com</span>
          <span>📞 0612151967</span>
          <span>🌍 Dar es Salaam, Tanzania</span>
        </div>
        <div>
          EASTC BDTS Research · Dr. Bernada Sianga · Academic Year 2025/2026
        </div>
        <div class="footer-copy">
          © 2026 Diabetes Assessment · Diabetes Risk Assessment System · All Rights Reserved
        </div>
      </div>

    </div>
    """, unsafe_allow_html=True)

    # ── Streamlit buttons for navigation (HTML links don't work in Streamlit) ──
    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🚀 Get Started (Login / Register)", use_container_width=True, type="primary"):
            st.session_state["page"] = "auth"; st.rerun()
    with c2:
        if st.button("🔬 Try Prediction", use_container_width=True):
            st.session_state["page"] = "prediction"; st.rerun()
