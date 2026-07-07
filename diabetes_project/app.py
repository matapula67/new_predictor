"""
app.py — Main entry point
Run:  streamlit run app.py
"""

import streamlit as st
import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from database.db_manager import initialize_database

from frontend.page_home       import render_home
from frontend.page_auth       import render_auth
from frontend.page_dashboard  import render_patient_dashboard
from frontend.page_prediction import render_prediction
from frontend.page_history    import render_history
from frontend.page_doctor     import render_doctor_contact
from frontend.page_doctor_dashboard import render_doctor_dashboard
from frontend.page_admin      import render_admin
from frontend.page_reports    import render_reports

from utils.i18n    import t, render_language_theme_settings
from utils.theme   import render_theme_css
from utils.chatbot import render_chatbot

st.set_page_config(
    page_title="Diabetes Assessment — Risk Prediction",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global styles ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

/* Body */
[data-testid="stAppViewContainer"] {
    background: #F4F6FB;
    font-family: 'Inter', sans-serif;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D1B4B 0%, #1A237E 50%, #1565C0 100%) !important;
    min-width: 240px !important;
}
[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] div { color: white !important; }

[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,0.10) !important;
    border: 1px solid rgba(255,255,255,0.22) !important;
    color: white !important;
    width: 100%; border-radius: 12px;
    margin: 3px 0; font-weight: 600;
    font-size: 0.88em; padding: 10px 14px;
    text-align: left !important;
    transition: all 0.2s;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(255,255,255,0.22) !important;
    transform: translateX(5px);
    border-color: rgba(255,255,255,0.4) !important;
}

/* Main content */
.main .block-container { padding: 24px 32px; max-width: 1400px; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
.stTabs [data-baseweb="tab"] {
    border-radius: 10px 10px 0 0 !important;
    font-weight: 600 !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: white; border-radius: 14px;
    padding: 16px; box-shadow: 0 2px 14px rgba(0,0,0,0.07);
}

/* Forms */
[data-testid="stForm"] {
    background: white; border-radius: 18px;
    padding: 24px; box-shadow: 0 4px 24px rgba(0,0,0,0.07);
}

/* Buttons */
.stButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #1565C0, #1976D2) !important;
    border: none !important;
    box-shadow: 0 4px 16px rgba(21,101,192,0.4) !important;
}

/* Dataframe */
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }

/* Hide default menu & footer */
#MainMenu, footer, header { visibility: hidden; }

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #F0F0F0; }
::-webkit-scrollbar-thumb { background: #1976D2; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

initialize_database()

if "page" not in st.session_state: st.session_state["page"] = "home"
if "user"  not in st.session_state: st.session_state["user"]  = None
if "lang"  not in st.session_state: st.session_state["lang"]  = "en"
if "theme" not in st.session_state: st.session_state["theme"] = "light"

render_theme_css()


def render_sidebar():
    with st.sidebar:
        # Logo
        st.markdown(f"""
        <div style="text-align:center; padding:20px 10px 10px;">
            <div style="font-size:2.5em;">🏥</div>
            <div style="font-size:1.3em; font-weight:900; letter-spacing:-0.5px; margin-top:4px;">
                {t('app_title')}
            </div>
            <div style="font-size:0.7em; opacity:0.7; margin-top:2px;">
                {t('app_subtitle')}
            </div>
        </div>
        """, unsafe_allow_html=True)

        user = st.session_state.get("user")

        if user:
            role_icon = {"admin": "👔", "doctor": "🩺"}.get(user["role"], "👤")
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.12); border:1px solid rgba(255,255,255,0.2);
                        border-radius:12px; padding:12px 14px; margin:10px 0;">
                <div style="font-size:1.6em; text-align:center;">
                    {role_icon}
                </div>
                <div style="font-weight:700; text-align:center; font-size:0.9em; margin-top:4px;">
                    {user['full_name']}
                </div>
                <div style="opacity:0.7; font-size:0.75em; text-align:center;">
                    {user['role'].capitalize()} · {user['email']}
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"**{t('nav_label')}**", help="Main menu")
            st.markdown('<div style="height:4px"></div>', unsafe_allow_html=True)

            if user["role"] == "doctor":
                # Doctors only see their own dashboard + the public home page.
                nav_items = [
                    ("🏠", t("nav_home"),            "home"),
                    ("🩺", t("nav_doctor_dashboard"), "doctor_dashboard"),
                ]
            elif user["role"] == "admin":
                nav_items = [
                    ("🏠", t("nav_home"),             "home"),
                    ("📊", t("nav_dashboard"),         "dashboard"),
                    ("🔬", t("nav_prediction"),        "prediction"),
                    ("📈", t("nav_history"),           "history"),
                    ("👨‍⚕️", t("nav_doctor"),           "doctor"),
                    ("📄", t("nav_reports"),           "reports"),
                    ("⚙️", t("nav_admin"),             "admin"),
                ]
            else:  # patient
                nav_items = [
                    ("🏠", t("nav_home"),            "home"),
                    ("📊", t("nav_dashboard"),        "dashboard"),
                    ("🔬", t("nav_prediction"),       "prediction"),
                    ("📈", t("nav_history"),          "history"),
                    ("👨‍⚕️", t("nav_doctor"),          "doctor"),
                    ("📄", t("nav_reports"),          "reports"),
                ]

            for icon, label, page_key in nav_items:
                if st.button(f"{icon}  {label}", key=f"nav_{page_key}"):
                    st.session_state["page"] = page_key
                    st.rerun()

            st.markdown("---")
            if st.button(t("logout")):
                st.session_state["user"] = None
                st.session_state["page"] = "home"
                st.rerun()
        else:
            st.markdown(f"**{t('menu_label')}**")
            for icon, label, page_key in [
                ("🏠", t("nav_home"), "home"),
                ("🔑", t("nav_login"), "auth"),
                ("📝", t("nav_register"), "register"),
                ("🔬", t("nav_try_prediction"), "prediction"),
            ]:
                if st.button(f"{icon}  {label}", key=f"nav_{page_key}"):
                    st.session_state["page"] = page_key
                    st.rerun()

        st.markdown("---")
        render_language_theme_settings()

        st.markdown("""
        <div style="position:fixed; bottom:16px; left:0; width:240px;
                    text-align:center; font-size:0.68em; opacity:0.5; padding:0 16px;">
            © 2026 Diabetes Assessment · EASTC BDTS<br>
            Dr. Bernada Sianga
        </div>
        """, unsafe_allow_html=True)


def _role_home_page():
    """Return (page_key, label) for the page that counts as 'home' for the current user."""
    user = st.session_state.get("user")
    if not user:
        return "home", t("nav_home")
    if user["role"] == "doctor":
        return "doctor_dashboard", t("nav_doctor_dashboard")
    if user["role"] == "admin":
        return "admin", t("nav_admin")
    return "dashboard", t("nav_dashboard")


def render_top_nav(current_page):
    """
    A small navigation bar shown above every page (except the public home
    page) so no page feels stand-alone. Lets the user jump back to their
    own home/dashboard, or to the public landing page, from anywhere.
    """
    if current_page == "home":
        return

    my_home_page, my_home_label = _role_home_page()

    col1, col2, col3 = st.columns([1.4, 1.4, 5])
    with col1:
        if st.button(t("back"), use_container_width=True, key="top_back_btn"):
            st.session_state["page"] = my_home_page
            st.rerun()
    with col2:
        if current_page != my_home_page:
            if st.button(f"🏠 {my_home_label}", use_container_width=True, key="top_myhome_btn"):
                st.session_state["page"] = my_home_page
                st.rerun()
        elif my_home_page != "home":
            if st.button(t("public_home"), use_container_width=True, key="top_publichome_btn"):
                st.session_state["page"] = "home"
                st.rerun()
    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)


def main():
    render_sidebar()
    render_chatbot()
    page = st.session_state.get("page","home")

    render_top_nav(page)

    if page == "home":
        render_home()
    elif page in ("auth","login"):
        render_auth()
    elif page == "register":
        render_auth()
    elif page == "dashboard":
        if not st.session_state.get("user"):
            st.warning("⚠️ Please login first to access your dashboard.")
            render_auth()
        else:
            render_patient_dashboard()
    elif page == "prediction":
        render_prediction()
    elif page == "history":
        if not st.session_state.get("user"):
            st.warning("⚠️ Please login to view your history.")
            render_auth()
        else:
            render_history()
    elif page == "doctor":
        render_doctor_contact()
    elif page == "doctor_dashboard":
        if st.session_state.get("user") and st.session_state["user"]["role"] == "doctor":
            render_doctor_dashboard()
        else:
            st.error("🔒 Doctor access only.")
    elif page == "admin":
        if st.session_state.get("user") and st.session_state["user"]["role"] == "admin":
            render_admin()
        else:
            st.error("🔒 Admin access only.")
    elif page == "reports":
        render_reports()
    else:
        render_home()


if __name__ == "__main__":
    main()
