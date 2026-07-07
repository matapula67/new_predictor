"""
utils/theme.py
===============
Dark / Light mode support. render_theme_css() injects the CSS overrides
needed on top of the base app.py styling depending on
st.session_state['theme'].
"""

import streamlit as st

LIGHT_CSS = """
<style>
[data-testid="stAppViewContainer"] { background: #F4F6FB; }
.main .block-container { color: #1A1A2E; }
[data-testid="stMetric"] { background: white; color:#1A1A2E; }
[data-testid="stForm"] { background: white; }
[data-testid="stDataFrame"] { background:white; }
</style>
"""

DARK_CSS = """
<style>
[data-testid="stAppViewContainer"] { background: #10131A; }
.main .block-container, .main .block-container p,
.main .block-container li, .main .block-container span,
.main .block-container label { color: #ECEFF4; }
.main .block-container h1, .main .block-container h2,
.main .block-container h3, .main .block-container h4 { color: #F5F7FA; }

[data-testid="stMetric"] {
    background: #1B1F2A !important; color:#ECEFF4 !important;
    box-shadow: 0 2px 14px rgba(0,0,0,0.35) !important;
}
[data-testid="stMetric"] label, [data-testid="stMetric"] div { color:#ECEFF4 !important; }

[data-testid="stForm"] {
    background: #1B1F2A !important;
    box-shadow: 0 4px 24px rgba(0,0,0,0.45) !important;
}

[data-testid="stDataFrame"] { background:#1B1F2A !important; }

.stTextInput input, .stNumberInput input, .stTextArea textarea,
.stDateInput input, div[data-baseweb="select"] > div {
    background:#232838 !important; color:#ECEFF4 !important;
    border-color:#333B4F !important;
}

.stTabs [data-baseweb="tab"] { color:#ECEFF4 !important; }
.stTabs [data-baseweb="tab-list"] { background:#181B24 !important; }

/* Keep the sidebar's own gradient — it already reads well in both themes */

/* Buttons that aren't "primary" need contrast in dark mode */
.stButton > button:not([kind="primary"]) {
    background:#232838 !important; color:#ECEFF4 !important;
    border:1px solid #333B4F !important;
}

hr { border-color:#333B4F !important; }
</style>
"""


def render_theme_css():
    """Call once per page render (app.py does this globally) to apply theme."""
    theme = st.session_state.get("theme", "light")
    st.markdown(DARK_CSS if theme == "dark" else LIGHT_CSS, unsafe_allow_html=True)
