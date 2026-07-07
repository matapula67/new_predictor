"""
utils/i18n.py
==============
Simple language-switching helper (English / Kiswahili) plus dark/light
theme helpers, both backed by st.session_state so the choice persists
as the user moves between pages.

Usage:
    from utils.i18n import t
    st.markdown(t("nav_home"))
"""

import streamlit as st

TRANSLATIONS = {
    # ── Sidebar / navigation ────────────────────────────────
    "app_title":        {"en": "Diabetes Assessment",        "sw": "Tathmini ya Kisukari"},
    "app_subtitle":      {"en": "Risk Prediction System",      "sw": "Mfumo wa Kutabiri Hatari"},
    "nav_label":         {"en": "NAVIGATION",                  "sw": "USOGEZAJI"},
    "menu_label":        {"en": "MENU",                        "sw": "MENYU"},
    "nav_home":          {"en": "Home",                        "sw": "Mwanzo"},
    "nav_login":         {"en": "Login",                       "sw": "Ingia"},
    "nav_register":      {"en": "Register",                    "sw": "Jisajili"},
    "nav_try_prediction":{"en": "Try Prediction",               "sw": "Jaribu Tathmini"},
    "nav_dashboard":     {"en": "My Dashboard",                 "sw": "Dashibodi Yangu"},
    "nav_prediction":    {"en": "Predict Risk",                 "sw": "Tathmini Hatari"},
    "nav_history":       {"en": "History & Trends",             "sw": "Historia na Mwenendo"},
    "nav_doctor":        {"en": "Contact Doctor",                "sw": "Wasiliana na Daktari"},
    "nav_reports":       {"en": "Reports & Export",              "sw": "Ripoti na Kupakua"},
    "nav_admin":         {"en": "Admin Analytics",               "sw": "Uchambuzi wa Msimamizi"},
    "nav_doctor_dashboard": {"en": "Doctor Dashboard",           "sw": "Dashibodi ya Daktari"},
    "logout":            {"en": "🚪  Logout",                    "sw": "🚪  Toka"},
    "back":              {"en": "⬅️ Back",                       "sw": "⬅️ Rudi Nyuma"},
    "public_home":       {"en": "🌍 Public Home",                "sw": "🌍 Ukurasa wa Umma"},

    # ── Settings panel ──────────────────────────────────────
    "settings_title":    {"en": "⚙️ SETTINGS",                  "sw": "⚙️ MIPANGILIO"},
    "language_label":    {"en": "🌐 Language",                  "sw": "🌐 Lugha"},
    "theme_label":       {"en": "🎨 Theme",                     "sw": "🎨 Muonekano"},
    "theme_light":       {"en": "☀️ Light Mode",                 "sw": "☀️ Muonekano Mweupe"},
    "theme_dark":        {"en": "🌙 Dark Mode",                  "sw": "🌙 Muonekano wa Giza"},

    # ── Export widget ───────────────────────────────────────
    "download_csv":      {"en": "⬇️ Download as CSV",            "sw": "⬇️ Pakua kama CSV"},
    "download_pdf":       {"en": "🖨️ Generate & Download as PDF", "sw": "🖨️ Tengeneza na Pakua kama PDF"},
    "click_download_pdf":{"en": "⬇️ Click Here to Download PDF", "sw": "⬇️ Bonyeza Hapa Kupakua PDF"},
    "generating_pdf":    {"en": "Generating your PDF file...",   "sw": "Inatengeneza faili lako la PDF..."},
    "pdf_ready":         {"en": "✅ PDF ready! Click the button above to download.",
                           "sw": "✅ PDF iko tayari! Bonyeza kitufe kilicho juu kupakua."},

    # ── Doctor contact page ─────────────────────────────────
    "send_request_btn":  {"en": "📤 Send Request",                "sw": "📤 Tuma Ombi"},
    "request_prepared":  {"en": "✅ Your consultation request has been prepared. "
                                  "Click below to open it in your own email app and send it to the doctor.",
                           "sw": "✅ Ombi lako la kuwasiliana na daktari limeandaliwa. "
                                  "Bonyeza chini kufungua barua pepe yako mwenyewe na kulituma kwa daktari."},
    "open_email_app":    {"en": "📧 Open in your Email App to Send →",
                           "sw": "📧 Fungua Programu ya Barua Pepe Kutuma →"},

    # ── Chatbot ──────────────────────────────────────────────
    "chatbot_title":     {"en": "🤖 App Assistant", "sw": "🤖 Msaidizi wa App"},
    "chatbot_subtitle":  {"en": "Ask me anything about how this app works",
                           "sw": "Niulize chochote kuhusu jinsi app hii inavyofanya kazi"},
    "chatbot_placeholder": {"en": "Ask a question about the app...",
                             "sw": "Uliza swali kuhusu app..."},
    "chatbot_greeting":  {"en": "Hi! I'm the app assistant 🤖 I can explain how any part of this "
                                  "app works — e.g. \"How do I contact a doctor?\" or "
                                  "\"How can I see my patients' history?\" (if you're a doctor). "
                                  "What would you like to know?",
                           "sw": "Habari! Mimi ni msaidizi wa app 🤖 Ninaweza kukueleza jinsi sehemu "
                                  "yoyote ya app hii inavyofanya kazi — mfano \"Nawezaje kuwasiliana na daktari?\" "
                                  "au \"Nawezaje kuona historia za wagonjwa wangu?\" (kama wewe ni daktari). "
                                  "Ungependa kujua nini?"},
}


def t(key: str) -> str:
    """Return the translated string for the current language (defaults to English)."""
    lang = st.session_state.get("lang", "en")
    entry = TRANSLATIONS.get(key)
    if not entry:
        return key
    return entry.get(lang, entry.get("en", key))


def get_lang() -> str:
    return st.session_state.get("lang", "en")


def get_theme() -> str:
    return st.session_state.get("theme", "light")


def render_language_theme_settings():
    """
    Renders the language + theme picker in the sidebar. Call this once,
    inside the sidebar, on every page (app.py does this globally).
    """
    if "lang" not in st.session_state:
        st.session_state["lang"] = "en"
    if "theme" not in st.session_state:
        st.session_state["theme"] = "light"

    st.markdown(f"**{t('settings_title')}**")

    lang_choice = st.selectbox(
        t("language_label"),
        options=["en", "sw"],
        format_func=lambda l: "🇬🇧 English" if l == "en" else "🇹🇿 Kiswahili",
        index=0 if st.session_state["lang"] == "en" else 1,
        key="lang_selector",
        label_visibility="collapsed",
    )
    if lang_choice != st.session_state["lang"]:
        st.session_state["lang"] = lang_choice
        st.rerun()

    theme_choice = st.selectbox(
        t("theme_label"),
        options=["light", "dark"],
        format_func=lambda th: t("theme_light") if th == "light" else t("theme_dark"),
        index=0 if st.session_state["theme"] == "light" else 1,
        key="theme_selector",
        label_visibility="collapsed",
    )
    if theme_choice != st.session_state["theme"]:
        st.session_state["theme"] = theme_choice
        st.rerun()
