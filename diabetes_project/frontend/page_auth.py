"""
frontend/page_auth.py
=====================
Login & Registration — full custom HTML + CSS forms inside Streamlit.
"""

import streamlit as st
from database.db_manager import create_user, get_user_by_email, update_last_login
from utils.auth import hash_password, verify_password


AUTH_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
.auth-wrap * { box-sizing: border-box; font-family: 'Inter', sans-serif; }

.auth-header {
    background: linear-gradient(135deg, #0D47A1, #1976D2);
    color: white; padding: 36px; border-radius: 20px;
    text-align: center; margin-bottom: 28px;
    box-shadow: 0 8px 32px rgba(13,71,161,0.3);
}
.auth-header h2 { margin: 0 0 6px; font-size: 1.8em; font-weight: 800; }
.auth-header p  { margin: 0; opacity: 0.85; font-size: 0.92em; }

.auth-card {
    background: white; border-radius: 20px; padding: 32px;
    box-shadow: 0 4px 28px rgba(0,0,0,0.09);
    margin-bottom: 16px;
}
.auth-section-title {
    font-size: 1em; font-weight: 700; color: #0D47A1;
    margin: 20px 0 10px; padding-bottom: 6px;
    border-bottom: 2px solid #E3F2FD;
    text-transform: uppercase; letter-spacing: 0.5px;
}
.info-box {
    background: #E8F5E9; border: 1px solid #A5D6A7;
    padding: 14px 18px; border-radius: 12px;
    font-size: 0.85em; color: #2E7D32; margin-top: 12px;
}
.demo-box {
    background: #E3F2FD; border: 1px solid #90CAF9;
    padding: 14px 18px; border-radius: 12px;
    font-size: 0.85em; color: #1565C0; margin-top: 8px;
    line-height: 1.7;
}
</style>
"""


def render_auth():
    st.markdown(AUTH_CSS, unsafe_allow_html=True)

    # ── Header ────────────────────────────────────────────────
    st.markdown("""
    <div class="auth-wrap">
      <div class="auth-header">
        <div style="font-size:2.4em; margin-bottom:10px;">🔐</div>
        <h2>Patient Authentication</h2>
        <p>Secure access to your personal diabetes risk dashboard</p>
      </div>
    </div>
    """, unsafe_allow_html=True)

    tab_login, tab_register = st.tabs(["🔑  Login", "📝  Register"])

    # ══════════════ LOGIN TAB ══════════════
    with tab_login:
        st.markdown('<div class="auth-card">', unsafe_allow_html=True)
        st.markdown('<div class="auth-section-title">🔑 Sign In to Your Account</div>', unsafe_allow_html=True)

        with st.form("login_form", clear_on_submit=False):
            st.markdown("**📧 Email Address**")
            email = st.text_input("Email", placeholder="yourname@example.com",
                                  label_visibility="collapsed")
            st.markdown("**🔒 Password**")
            password = st.text_input("Password", type="password",
                                     placeholder="Enter your password",
                                     label_visibility="collapsed")

            st.markdown("**👔 Login As / Ingia Kama**")
            login_role = st.selectbox(
                "LoginRole",
                ["patient", "doctor", "admin"],
                format_func=lambda r: {"patient": "🧑 Patient / Mgonjwa",
                                        "doctor": "🩺 Doctor / Daktari",
                                        "admin": "👔 Admin"}[r],
                label_visibility="collapsed",
            )

            col_r, col_f = st.columns([1, 1])
            with col_r:
                remember = st.checkbox("Remember me")

            st.markdown("")
            submitted = st.form_submit_button(
                "🔑  Login to Dashboard", use_container_width=True,
                type="primary"
            )

        if submitted:
            if not email or not password:
                st.error("⚠️ Please enter both email and password.")
            else:
                user = get_user_by_email(email.strip().lower())
                if user and verify_password(password, user["password_hash"]):
                    if user["role"] != login_role:
                        st.error(
                            f"❌ Umejisajili kama **{user['role'].capitalize()}**, "
                            f"huwezi kuingia kama **{login_role.capitalize()}**.\n\n"
                            f"You registered as **{user['role'].capitalize()}** — "
                            f"you cannot log in as **{login_role.capitalize()}**. "
                            f"Please select the correct role above."
                        )
                    else:
                        update_last_login(user["id"])
                        st.session_state["user"] = user
                        st.success(f"✅ Welcome back, **{user['full_name']}**! Redirecting...")
                        if user["role"] == "doctor":
                            st.session_state["page"] = "doctor_dashboard"
                        elif user["role"] == "admin":
                            st.session_state["page"] = "admin"
                        else:
                            st.session_state["page"] = "dashboard"
                        st.rerun()
                else:
                    st.error("❌ Invalid email or password. Please try again.")

        st.markdown("""
        <div class="demo-box">
            <strong>🧪 Demo Credentials:</strong><br>
            👔 Admin: <code>admin@diabetes.ai</code> / <code>Admin@123</code> — select "Admin"<br>
            🧑 Patient: <code>patient@test.com</code> / <code>Test@123</code> — select "Patient"<br><br>
            ⚠️ <strong>Note:</strong> the role you pick above must match the role you registered
            with, or login will be blocked.
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("❓ Forgot Password?", use_container_width=True):
                st.info("📧 Contact admin@diabetes.ai for password reset assistance.")
        with col2:
            if st.button("📝 Create New Account →", use_container_width=True):
                st.session_state["page"] = "register"
                st.rerun()

    # ══════════════ REGISTER TAB ══════════════
    with tab_register:
        st.markdown('<div class="auth-card">', unsafe_allow_html=True)
        st.markdown('<div class="auth-section-title">👤 Personal Information</div>', unsafe_allow_html=True)

        with st.form("register_form", clear_on_submit=False):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**👤 Full Name \\***")
                full_name = st.text_input("Full Name", placeholder="e.g. John Mwamba",
                                          label_visibility="collapsed")
                st.markdown("**📧 Email Address \\***")
                email_reg = st.text_input("Email Reg", placeholder="john@example.com",
                                          label_visibility="collapsed")
                st.markdown("**📱 Phone Number**")
                phone = st.text_input("Phone", placeholder="+255 7XX XXX XXX",
                                      label_visibility="collapsed")

            with col2:
                st.markdown("**⚧ Gender \\***")
                gender = st.selectbox("Gender", ["Male", "Female", "Other"],
                                      label_visibility="collapsed")
                st.markdown("**🎂 Age \\***")
                age = st.number_input("Age", min_value=18, max_value=110, value=30,
                                      label_visibility="collapsed")
                st.markdown("**👔 Account Type**")
                role = st.selectbox("Role", ["patient", "doctor"],
                                    label_visibility="collapsed")

            st.markdown('<div class="auth-section-title">🔒 Security</div>', unsafe_allow_html=True)
            col3, col4 = st.columns(2)
            with col3:
                st.markdown("**Password \\***")
                pwd1 = st.text_input("Pwd1", type="password",
                                     placeholder="Minimum 6 characters",
                                     label_visibility="collapsed")
            with col4:
                st.markdown("**Confirm Password \\***")
                pwd2 = st.text_input("Pwd2", type="password",
                                     placeholder="Repeat your password",
                                     label_visibility="collapsed")

            agree = st.checkbox("✅ I agree to the Terms of Service and Privacy Policy")
            submitted_reg = st.form_submit_button(
                "🚀  Create My Account", use_container_width=True, type="primary"
            )

        if submitted_reg:
            errors = []
            if not full_name:    errors.append("Full name is required.")
            if not email_reg:    errors.append("Email address is required.")
            if len(pwd1) < 6:    errors.append("Password must be at least 6 characters.")
            if pwd1 != pwd2:     errors.append("Passwords do not match.")
            if not agree:        errors.append("You must accept the Terms of Service.")

            if errors:
                for e in errors:
                    st.error(f"⚠️ {e}")
            else:
                pwd_hash = hash_password(pwd1)
                user_id  = create_user(
                    full_name.strip(), email_reg.strip().lower(),
                    phone.strip(), gender, int(age), pwd_hash, role
                )
                if user_id:
                    st.success(
                        f"🎉 Account created successfully as **{role.capitalize()}**! "
                        f"Please go to the Login tab and select **{role.capitalize()}** "
                        f"as your login role to continue."
                    )
                    st.balloons()
                else:
                    st.error("❌ This email is already registered. Please login instead.")

        st.markdown("""
        <div class="info-box">
            🔒 Your data is encrypted and never shared with third parties.
            Password is hashed with SHA-256 + salt before storage.
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
