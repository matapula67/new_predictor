"""
utils/chatbot.py
=================
A lightweight, rule-based "App Assistant" chat widget shown on every
page (rendered once from app.py). It does NOT call any external AI
API — instead it "knows" the real structure/behaviour of this app
(its pages, buttons and workflows) and matches the user's question
against that knowledge base, so the answer always reflects what the
app actually does. It also adapts its answer depending on whether the
signed-in user is a patient, doctor, or admin.

Add new Q&A pairs to KNOWLEDGE_BASE to teach the bot about new
features as the app grows.
"""

import streamlit as st
from utils.i18n import t, get_lang


# Each entry: (keywords, role_restriction_or_None, answer_en, answer_sw)
# The bot picks the first entry whose keywords all/any match (see _match).
KNOWLEDGE_BASE = [
    (
        ["contact", "doctor", "wasiliana", "daktari"],
        "patient",
        "To contact a doctor: open **👨‍⚕️ Contact Doctor** from the sidebar. "
        "You can (1) tap *Contact ... on WhatsApp* on any specialist card, "
        "(2) type a custom number under *Custom WhatsApp Message* and tap "
        "*Open WhatsApp*, or (3) fill in *Email Consultation Request* and tap "
        "*Send Request* — this opens the message in your own email app, ready "
        "to send. Every attempt is logged so your doctor can see it on their "
        "dashboard.",
        "Kuwasiliana na daktari: fungua **👨‍⚕️ Wasiliana na Daktari** kwenye "
        "menyu ya pembeni. Unaweza (1) bonyeza *Contact ... on WhatsApp* kwenye "
        "kadi ya daktari, (2) andika namba maalum chini ya *Custom WhatsApp "
        "Message* kisha bonyeza *Open WhatsApp*, au (3) jaza fomu ya *Email "
        "Consultation Request* kisha bonyeza *Send Request* — hii itafungua "
        "ujumbe kwenye barua pepe yako tayari kutumwa. Kila jaribio linahifadhiwa "
        "ili daktari wako aweze kuliona kwenye dashibodi yake.",
    ),
    (
        ["patient history", "history ya patient", "wagonjwa", "patients", "tathmini za wagonjwa", "registry"],
        "doctor",
        "As a doctor, open **🩺 Doctor Dashboard** from the sidebar. It lists "
        "every registered patient with their name, email, phone, latest risk "
        "level and confidence. Use the search box or the risk filter to find "
        "someone quickly, then tap on a patient's card to expand their full "
        "assessment details (age, smoking history, BMI, glucose, blood "
        "pressure, cholesterol, etc.) and see whether/how they contacted a "
        "doctor (WhatsApp or Email, and whether it succeeded or failed). You "
        "can also export the whole registry as CSV or PDF at the bottom of "
        "the page.",
        "Kama daktari, fungua **🩺 Doctor Dashboard** kwenye menyu ya pembeni. "
        "Inaonyesha kila mgonjwa aliyesajiliwa pamoja na jina, barua pepe, "
        "namba ya simu, kiwango cha hatari cha mwisho na uhakika wake. Tumia "
        "kisanduku cha kutafuta au kichujio cha hatari kupata mgonjwa haraka, "
        "kisha bonyeza kadi ya mgonjwa kuona tathmini zake zote (umri, historia "
        "ya uvutaji, BMI, glucose, presha, cholesterol n.k.) na kama "
        "aliwasiliana na daktari (WhatsApp au Email) na kama ilifanikiwa au la. "
        "Unaweza pia kupakua orodha nzima kama CSV au PDF chini ya ukurasa.",
    ),
    (
        ["predict", "risk", "assessment", "tathmini", "hatari ya kisukari", "fanya tathmini"],
        None,
        "Go to **🔬 Predict Risk** in the sidebar, fill in the demographic, "
        "lifestyle and clinical form, then tap *Analyse My Diabetes Risk*. "
        "You'll instantly get a risk level (High/Medium/Low), probability "
        "breakdown, an AI explanation of the key contributing factors, and "
        "personalised health recommendations.",
        "Fungua **🔬 Tathmini Hatari** kwenye menyu ya pembeni, jaza fomu ya "
        "taarifa binafsi, mtindo wa maisha na kliniki, kisha bonyeza *Analyse "
        "My Diabetes Risk*. Utapata mara moja kiwango cha hatari (Juu/Kati/Chini), "
        "asilimia za uwezekano, maelezo ya sababu kuu, na ushauri wa kiafya "
        "uliobinafsishwa.",
    ),
    (
        ["download", "export", "pakua", "csv", "pdf", "report", "ripoti"],
        None,
        "Open **📄 Reports & Export** from the sidebar. Every download area in "
        "this app follows the same pattern: the **CSV** download button is on "
        "top, and the **PDF** generate/download button is below it — just tap "
        "the one you need.",
        "Fungua **📄 Ripoti na Kupakua** kwenye menyu ya pembeni. Kila sehemu ya "
        "kupakua kwenye app hii inafuata mtindo ule ule: kitufe cha kupakua "
        "**CSV** kiko juu, na kitufe cha kutengeneza/kupakua **PDF** kiko chini "
        "yake — bonyeza unachohitaji.",
    ),
    (
        ["history", "trend", "mwenendo", "historia yangu"],
        "patient",
        "Open **📈 History & Trends** to see charts of how your BMI, glucose, "
        "blood pressure and risk level have changed over time, plus AI "
        "insights comparing your latest and earliest assessments.",
        "Fungua **📈 Historia na Mwenendo** kuona chati za jinsi BMI, glucose, "
        "presha na kiwango cha hatari vilivyobadilika kwa muda, pamoja na "
        "maarifa ya AI yanayolinganisha tathmini yako ya mwisho na ya kwanza.",
    ),
    (
        ["register", "sajili", "account", "akaunti", "sign up"],
        None,
        "Go to **📝 Register**, fill in your name, email, phone, gender, age "
        "and a password, choose whether you're registering as a *patient* or "
        "*doctor*, then create your account. Afterwards, log in from the "
        "**🔑 Login** tab using the same role you registered with.",
        "Fungua **📝 Jisajili**, jaza jina lako, barua pepe, namba ya simu, "
        "jinsia, umri na nywila, chagua kama unajisajili kama *mgonjwa* au "
        "*daktari*, kisha tengeneza akaunti yako. Baadaye, ingia kwenye kichupo "
        "cha **🔑 Ingia** ukitumia aina ile ile uliyosajili nayo.",
    ),
    (
        ["language", "lugha", "kiswahili", "english"],
        None,
        "You can switch the app's language any time from the **⚙️ Settings** "
        "section in the sidebar — choose English or Kiswahili.",
        "Unaweza kubadilisha lugha ya app wakati wowote kwenye sehemu ya "
        "**⚙️ Mipangilio** kwenye menyu ya pembeni — chagua Kiingereza au "
        "Kiswahili.",
    ),
    (
        ["theme", "dark mode", "light mode", "giza", "mweupe", "muonekano"],
        None,
        "You can switch between Light Mode and Dark Mode from the "
        "**⚙️ Settings** section in the sidebar.",
        "Unaweza kubadilisha kati ya Muonekano Mweupe na Muonekano wa Giza "
        "kwenye sehemu ya **⚙️ Mipangilio** kwenye menyu ya pembeni.",
    ),
    (
        ["admin", "analytics", "msimamizi", "takwimu"],
        "admin",
        "Open **⚙️ Admin Analytics** to see population-level statistics: risk "
        "distribution, demographics, trends over time, and model performance "
        "metrics, plus a full exportable table of every patient record.",
        "Fungua **⚙️ Uchambuzi wa Msimamizi** kuona takwimu za jumla: mgawanyo "
        "wa hatari, demografia, mwenendo kwa muda, na vipimo vya utendaji wa "
        "modeli, pamoja na jedwali kamili la kupakua la rekodi za wagonjwa "
        "wote.",
    ),
    (
        ["login", "ingia", "password", "nywila", "sign in"],
        None,
        "Go to **🔑 Login**, enter your email and password, and select the "
        "role you registered with (Patient / Doctor / Admin) before tapping "
        "*Login to Dashboard*.",
        "Fungua **🔑 Ingia**, weka barua pepe na nywila yako, kisha chagua aina "
        "uliyosajili nayo (Mgonjwa / Daktari / Msimamizi) kabla ya kubonyeza "
        "*Login to Dashboard*.",
    ),
]


def _match(question: str, user_role: str):
    q = question.lower()
    best = None
    best_score = 0
    for keywords, role_restriction, ans_en, ans_sw in KNOWLEDGE_BASE:
        if role_restriction and user_role != role_restriction:
            continue
        score = sum(1 for kw in keywords if kw in q)
        if score > best_score:
            best_score = score
            best = (ans_en, ans_sw)
    if best_score == 0:
        # Retry ignoring role restriction, in case a doctor asks a patient
        # question or vice-versa — still better than a generic fallback.
        for keywords, _role, ans_en, ans_sw in KNOWLEDGE_BASE:
            score = sum(1 for kw in keywords if kw in q)
            if score > best_score:
                best_score = score
                best = (ans_en, ans_sw)
    return best


FALLBACK_EN = (
    "I'm not sure about that specific question, but here's what I can help "
    "with: taking a risk assessment (**Predict Risk**), viewing your history "
    "(**History & Trends**), contacting a doctor (**Contact Doctor**), "
    "downloading CSV/PDF reports (**Reports & Export**), or — if you're a "
    "doctor — viewing your patients (**Doctor Dashboard**). Try asking about "
    "one of those!"
)
FALLBACK_SW = (
    "Sina uhakika kuhusu swali hilo mahususi, lakini ninaweza kukusaidia na: "
    "kufanya tathmini ya hatari (**Tathmini Hatari**), kuona historia yako "
    "(**Historia na Mwenendo**), kuwasiliana na daktari (**Wasiliana na "
    "Daktari**), kupakua ripoti za CSV/PDF (**Ripoti na Kupakua**), au — kama "
    "wewe ni daktari — kuona wagonjwa wako (**Doctor Dashboard**). Jaribu "
    "kuuliza kuhusu mojawapo ya hayo!"
)


def get_answer(question: str) -> str:
    user = st.session_state.get("user")
    role = user["role"] if user else None
    match = _match(question, role)
    lang = get_lang()
    if match:
        return match[0] if lang == "en" else match[1]
    return FALLBACK_EN if lang == "en" else FALLBACK_SW


def render_chatbot():
    """
    Renders a toggleable App Assistant in the sidebar, present on every
    page since app.py calls this once from render_sidebar().

    Note: st.chat_input cannot be nested inside layout containers like
    st.expander/columns/tabs, so we use a plain toggle button instead of
    an expander to show/hide the chat panel.
    """
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []
    if "chat_open" not in st.session_state:
        st.session_state["chat_open"] = False

    with st.sidebar:
        st.markdown("---")
        if st.button(t("chatbot_title"), use_container_width=True, key="chat_toggle_btn"):
            st.session_state["chat_open"] = not st.session_state["chat_open"]

        if st.session_state["chat_open"]:
            st.caption(t("chatbot_subtitle"))

            if not st.session_state["chat_history"]:
                st.info(t("chatbot_greeting"))

            for role, msg in st.session_state["chat_history"][-8:]:
                with st.chat_message(role):
                    st.markdown(msg)

            question = st.chat_input(t("chatbot_placeholder"), key="chatbot_input")
            if question:
                answer = get_answer(question)
                st.session_state["chat_history"].append(("user", question))
                st.session_state["chat_history"].append(("assistant", answer))
                st.rerun()
