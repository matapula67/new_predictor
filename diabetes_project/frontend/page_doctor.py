"""
frontend/page_doctor.py
=======================
Doctor Contact Page — HTML+CSS specialist cards + WhatsApp + Email.
"""

import streamlit as st
import urllib.parse
from database.db_manager import log_doctor_contact
from utils.email_sender import is_valid_email
from utils.i18n import t

DOC_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.doc-wrap * { box-sizing:border-box; font-family:'Inter',sans-serif; }

.doc-header {
    background: linear-gradient(135deg,#004D40,#00695C,#00897B);
    color:white; padding:32px 36px; border-radius:20px;
    text-align:center; margin-bottom:28px;
    box-shadow:0 8px 32px rgba(0,77,64,0.3);
}
.doc-header h2 { margin:0 0 6px; font-size:1.8em; font-weight:800; }
.doc-header p  { margin:0; opacity:0.85; font-size:0.9em; }

.doc-cards { display:grid; grid-template-columns:repeat(3,1fr); gap:18px; margin-bottom:28px; }
.doc-card {
    background:white; border-radius:18px; padding:26px 20px;
    box-shadow:0 4px 24px rgba(0,0,0,0.09); text-align:center;
    border-top:4px solid #00897B; transition:transform 0.25s;
}
.doc-card:hover { transform:translateY(-5px); box-shadow:0 10px 32px rgba(0,137,123,0.2); }
.doc-avatar { font-size:3em; margin-bottom:10px; }
.doc-name   { font-weight:800; color:#004D40; font-size:1.05em; margin-bottom:4px; }
.doc-spec   { font-size:0.82em; color:#666; margin-bottom:16px; }
.btn-wa {
    display:inline-block; background:#25D366; color:white;
    padding:10px 22px; border-radius:30px; text-decoration:none;
    font-weight:700; font-size:0.85em;
    box-shadow:0 3px 12px rgba(37,211,102,0.35);
    transition:all 0.25s;
}
.btn-wa:hover { background:#1EBE5A; transform:translateY(-2px); }

.comm-card {
    background:white; border-radius:18px; padding:26px;
    box-shadow:0 4px 24px rgba(0,0,0,0.08); margin-bottom:18px;
}
.comm-title {
    font-size:1em; font-weight:800; color:#004D40;
    text-transform:uppercase; letter-spacing:0.5px;
    padding-bottom:8px; margin-bottom:16px;
    border-bottom:2px solid #E0F2F1;
}
.risk-summary {
    background:#E0F2F1; border:1px solid #80CBC4;
    border-radius:14px; padding:18px; margin-bottom:12px;
    font-size:0.88em;
}
</style>
"""


def render_doctor_contact():
    st.markdown(DOC_CSS, unsafe_allow_html=True)

    user   = st.session_state.get("user")
    result = st.session_state.get("latest_result", {})
    risk   = result.get("risk_level", "Unknown")
    conf   = result.get("confidence", 0)
    pname  = user["full_name"] if user else "Patient"

    st.markdown("""
    <div class="doc-wrap">
      <div class="doc-header">
        <div style="font-size:2.4em;margin-bottom:10px;">👨‍⚕️</div>
        <h2>Contact a Healthcare Specialist</h2>
        <p>Connect directly with diabetes specialists for professional medical advice</p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Specialist Cards ──────────────────────────────────────
    st.markdown("### 🏥 Available Specialists")
    doctors = [
        {"name":"Dr. Amina Hassan",  "spec":"Endocrinologist",     "phone":"255712345678","email":"amina.hassan@hospital.co.tz","icon":"👩‍⚕️"},
        {"name":"Dr. John Mwamba",   "spec":"Internal Medicine",   "phone":"255723456789","email":"john.mwamba@hospital.co.tz", "icon":"👨‍⚕️"},
        {"name":"Dr. Fatuma Ally",   "spec":"General Practitioner","phone":"255734567890","email":"fatuma.ally@hospital.co.tz", "icon":"👩‍⚕️"},
    ]

    card_cols = st.columns(3)
    for col, d in zip(card_cols, doctors):
        wa_msg  = urllib.parse.quote(
            f"Hello {d['name']},\n\n"
            f"My name is {pname}.\n"
            f"My diabetes AI risk result is: *{risk}* (Confidence: {conf:.1f}%).\n\n"
            f"I would like to request a consultation. Please assist me. Thank you."
        )
        wa_link = f"https://wa.me/{d['phone']}?text={wa_msg}"
        with col:
            st.markdown(f"""
            <div class="doc-card">
                <div class="doc-avatar">{d['icon']}</div>
                <div class="doc-name">{d['name']}</div>
                <div class="doc-spec">{d['spec']}</div>
                <div style="font-size:0.78em; color:#555; margin-bottom:4px;">📱 +{d['phone']}</div>
                <div style="font-size:0.78em; color:#555; margin-bottom:14px;">📧 {d['email']}</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"💬 Contact {d['name'].split()[1]} on WhatsApp",
                        key=f"wa_card_{d['phone']}", use_container_width=True):
                if user:
                    log_doctor_contact(user["id"], d["name"], d["phone"], "whatsapp", "opened",
                                       message=f"Quick contact from specialist card. Risk: {risk}")
                st.markdown(f"""
                <a href="{wa_link}" target="_blank" style="
                    display:inline-block; background:#25D366; color:white;
                    padding:10px 22px; border-radius:30px; text-decoration:none;
                    font-weight:700; font-size:0.85em; margin-top:6px;
                    box-shadow:0 3px 12px rgba(37,211,102,0.35);">
                    ✅ Click to Open WhatsApp →
                </a>""", unsafe_allow_html=True)

    # ── Risk Summary Box ──────────────────────────────────────
    if result:
        st.markdown(f"""
        <div class="risk-summary">
            <strong>📊 Your Latest Risk Summary</strong><br>
            Risk Level: <strong>{risk}</strong> &nbsp;|&nbsp;
            Confidence: <strong>{conf:.1f}%</strong> &nbsp;|&nbsp;
            High: {result.get('high_prob',0):.1f}% &nbsp;|&nbsp;
            Medium: {result.get('medium_prob',0):.1f}% &nbsp;|&nbsp;
            Low: {result.get('low_prob',0):.1f}%
        </div>
        """, unsafe_allow_html=True)

    # ── Custom WhatsApp ───────────────────────────────────────
    st.markdown('<div class="comm-card">', unsafe_allow_html=True)
    st.markdown('<div class="comm-title">💬 Custom WhatsApp Message</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("**Doctor's WhatsApp Number**")
        doctor_phone = st.text_input("DocPhone", placeholder="+255 712 345 678",
                                     label_visibility="collapsed")
        st.markdown("**Message (auto-filled with your risk result)**")
        custom_msg = st.text_area("Msg", height=140, label_visibility="collapsed",
            value=(
                f"Hello Doctor,\n\n"
                f"My name is {pname}.\n"
                f"My diabetes AI risk result is: {risk} (Confidence: {conf:.1f}%).\n\n"
                f"I would like to request a medical consultation. "
                f"Please assist me. Thank you."
            ))

    with col2:
        st.markdown("**📌 Emergency Contacts**")
        st.markdown("""
        <div style="background:#FFF8E1;border:1px solid #FFE082;padding:14px;
                    border-radius:12px;font-size:0.82em;color:#E65100;">
            🏥 <strong>Hospital:</strong><br>+255 700 111 000<br><br>
            🚑 <strong>Ambulance:</strong><br>+255 700 222 000<br><br>
            📞 <strong>Health Hotline:</strong><br>+255 800 110 003
        </div>
        """, unsafe_allow_html=True)

    if st.button("📱 Open WhatsApp", use_container_width=True):
        if doctor_phone:
            phone  = doctor_phone.replace("+","").replace(" ","")
            enc    = urllib.parse.quote(custom_msg)
            link   = f"https://wa.me/{phone}?text={enc}"
            if user:
                log_doctor_contact(user["id"], "Custom Doctor", phone, "whatsapp", "opened",
                                   message=custom_msg)
            st.markdown(f"""
            <a href="{link}" target="_blank" style="
                display:inline-block; background:#25D366; color:white;
                padding:13px 32px; border-radius:30px; text-decoration:none;
                font-weight:700; font-size:1em; margin-top:10px;
                box-shadow:0 4px 16px rgba(37,211,102,0.4);">
                ✅ Click to Open WhatsApp →
            </a>""", unsafe_allow_html=True)
        else:
            st.warning("Please enter the doctor's WhatsApp number first.")

    st.markdown('</div>', unsafe_allow_html=True)

    # ── Email Form ────────────────────────────────────────────
    st.markdown('<div class="comm-card">', unsafe_allow_html=True)
    st.markdown('<div class="comm-title">📧 Email Consultation Request</div>',
                unsafe_allow_html=True)

    with st.form("email_form"):
        e1, e2 = st.columns(2)
        with e1:
            st.markdown("**Doctor's Email**")
            doc_email = st.text_input("DocEmail", placeholder="doctor@hospital.com",
                                      label_visibility="collapsed")
            st.markdown("**Subject**")
            subject   = st.text_input("Subject",
                                      value=f"Diabetes Consultation Request — {risk}",
                                      label_visibility="collapsed")
        with e2:
            st.markdown("**Your Email**")
            my_email  = st.text_input("MyEmail",
                                      value=user["email"] if user else "",
                                      label_visibility="collapsed")
            st.markdown("**Preferred Appointment Date**")
            pref_date = st.date_input("Date", label_visibility="collapsed")

        st.markdown("**Message**")
        email_body = st.text_area("Body", height=130, label_visibility="collapsed",
            value=(
                f"Dear Doctor,\n\n"
                f"I am writing to request a consultation regarding my diabetes risk assessment result.\n\n"
                f"Patient Name: {pname}\n"
                f"Risk Level: {risk}\n"
                f"AI Confidence: {conf:.1f}%\n\n"
                f"Preferred appointment date: {pref_date}\n\n"
                f"Please advise on recommended next steps. Thank you."
            ))
        send = st.form_submit_button(t("send_request_btn"), use_container_width=True,
                                     type="primary")

    if send:
        errors = []
        if not doc_email:
            errors.append("Please enter the doctor's email address.")
        elif not is_valid_email(doc_email):
            errors.append("The doctor's email address does not look valid/active.")
        if not pname or pname == "Patient":
            errors.append("Your patient profile name is missing — please log in first.")
        if not my_email or not is_valid_email(my_email):
            errors.append("Please enter a valid email address for yourself.")

        if errors:
            for e in errors:
                st.warning(f"⚠️ {e}")
        else:
            # This app does not require SMTP server credentials: the request
            # is always handed off to the patient's own email app via a
            # mailto: link, which is logged as an "opened" contact attempt.
            if user:
                log_doctor_contact(
                    user["id"], "Custom Doctor", doc_email, "email",
                    "opened", message=email_body,
                )

            mailto = (
                f"mailto:{doc_email}"
                f"?subject={urllib.parse.quote(subject)}"
                f"&body={urllib.parse.quote(email_body)}"
                f"&cc={my_email}"
            )
            st.success(t("request_prepared"))
            st.markdown(f"""
            <a href="{mailto}" style="
                display:inline-block; background:#1976D2; color:white;
                padding:13px 32px; border-radius:30px; text-decoration:none;
                font-weight:700; font-size:1em; margin-top:10px;
                box-shadow:0 4px 16px rgba(25,118,210,0.4);">
                {t('open_email_app')}
            </a>""", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
