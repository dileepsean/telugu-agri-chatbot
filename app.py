"""Telugu-first food-safety and post-harvest guide for street vendors and small farmers."""

from __future__ import annotations

import os
from pathlib import Path

import streamlit as st

from foodguide.answer import LLMConfig, answer_question
from foodguide.knowledge import load_knowledge
from foodguide.retrieve import Retriever
from foodguide.texts import DISCLAIMER

ROOT = Path(__file__).resolve().parent

UI = {
    "te": {
        "page": "ఆహార భద్రత సహాయి",
        "title": "తెలుగు ఆహార సహాయి",
        "subtitle": "వీధి ఆహార విక్రేతలకు మరియు చిన్న రైతులకు · ఆంధ్రప్రదేశ్ మరియు తెలంగాణ",
        "intro": (
            "షెడ్యూల్ 4 పరిశుభ్రత, ఎఫ్ఎస్ఎస్ఏఐ నమోదు, నీరు, మంచు, నూనె, ఉష్ణోగ్రతలు, "
            "చేతులు, తెగుళ్లు, మరియు కోత తర్వాత నిల్వ గురించి అడగండి. "
            "ప్రతి సమాధానానికి మూలం ఉంటుంది. చట్టపరమైన నిర్ణయం కాదు."
        ),
        "lang": "భాష",
        "mode": "సమాధాన శైలి",
        "local": "స్థానిక నోట్స్ (కీ అవసరం లేదు)",
        "fluent": "ఫ్లూయెంట్ (ఐచ్ఛిక కీ)",
        "ask": "మీ ప్రశ్న రాయండి",
        "samples": "ఉదాహరణ ప్రశ్నలు",
        "clear": "సంభాషణ చెరిపేయి",
        "about": "ఈ గైడ్ గురించి",
        "about_body": (
            "డా. వై. దిలీప్‌సీన్, పీహెచ్‌డీ, ప్రాసెసింగ్ అండ్ ఫుడ్ ఇంజనీరింగ్. "
            "వీధి ఆహార విక్రేతల కోసం ఆహార-భద్రత మార్గదర్శి, చిన్న రైతుల కోత తర్వాత నోట్స్‌తో."
        ),
        "checks": "ఈ రోజు స్టాల్ తనిఖీ",
        "check_items": [
            "పని ముందు, మరుగుదొడ్డి తర్వాత చేతులు సబ్బుతో కడుక్కోండి.",
            "వేడి ఆహారం కనీసం 60°C. ఫ్రిజ్ 4°C నుంచి 6°C.",
            "వేపుడు నూనెలో TPC 25% దాటితే ఆ నూనె ఆపండి.",
            "వంట నీరు, జ్యూస్ మంచు తాగడానికి పనికొచ్చే నీరే.",
            "ఆహారం కప్పి ఉంచండి. అమ్ముతున్నప్పుడు స్ప్రే చేయకండి.",
        ],
        "working": "నోట్స్ చూస్తున్నాను…",
        "empty": "పైన ఒక ఉదాహరణ నొక్కండి, లేదా మీ స్టాల్ ప్రశ్న రాయండి.",
        "no_key": "ఫ్లూయెంట్ మోడ్‌కు GEMINI_API_KEY లేదా OPENAI_API_KEY కావాలి. ఇప్పుడు స్థానిక నోట్స్ వాడుతున్నాము. కీ లేకుండా గైడ్ పని చేస్తుంది.",
        "key_ready": "భాషా కీ కనిపించింది. కీని తెరపై చూపించము.",
        "provider": "ఫ్లూయెంట్ సేవ",
        "matches": "సరిపోయిన నోట్స్",
    },
    "en": {
        "page": "Food safety guide",
        "title": "Telugu food safety guide",
        "subtitle": "For street-food vendors and small farmers · Andhra Pradesh and Telangana",
        "intro": (
            "Ask about Schedule 4 hygiene, FSSAI registration, water, ice, cooking oil, "
            "temperatures, hands, pests, and post-harvest storage. "
            "Every answer names its source. This is not a legal ruling."
        ),
        "lang": "Language",
        "mode": "Answer style",
        "local": "Local notes (no key)",
        "fluent": "Fluent (optional key)",
        "ask": "Type your question",
        "samples": "Example questions",
        "clear": "Clear conversation",
        "about": "About this guide",
        "about_body": (
            "Dr. Y. Dileepsean, PhD, Processing and Food Engineering. "
            "A food-safety guide for street-food vendors, with post-harvest notes for small farmers."
        ),
        "checks": "Stall checks for today",
        "check_items": [
            "Wash hands with soap before work and after the toilet.",
            "Keep hot food at least 60°C. Fridge at 4°C to 6°C.",
            "Stop frying oil once TPC is above 25%.",
            "Cooking water and ice for juice must be potable.",
            "Keep food covered. Do not spray while you are serving.",
        ],
        "working": "Looking through the notes…",
        "empty": "Choose an example above, or type a question from your stall.",
        "no_key": "Fluent mode needs GEMINI_API_KEY or OPENAI_API_KEY. Showing local notes instead. The guide works with no key.",
        "key_ready": "A language-model key is available. The key is not shown.",
        "provider": "Fluent service",
        "matches": "Matched notes",
    },
}

SAMPLES = {
    "te": [
        "వీధి ఆహార బండి పని ఉపరితలం నేల నుంచి ఎంత ఎత్తులో ఉండాలి?",
        "వేపుడు నూనెలో టోటల్ పోలార్ కాంపౌండ్స్ పరిమితి ఎంత?",
        "ఫాస్కోస్‌లో ఎఫ్ఎస్ఎస్ఏఐ నమోదు ఎలా చేయాలి?",
        "జ్యూస్‌లో వేసే మంచు ఎలాంటి నీటితో చేయాలి?",
        "వంట మొదలుపెట్టే ముందు చేతులు ఎలా కడగాలి?",
        "వరి కోత తర్వాత ధాన్యం తేమ ఎంతకు ఆరబెట్టాలి?",
    ],
    "en": [
        "How high above the ground should a street food cart working surface be?",
        "What is the FSSAI limit for total polar compounds in frying oil?",
        "How do I apply for FSSAI registration on FoSCoS?",
        "Is it safe to put untreated ice into juice?",
        "When should a food handler wash their hands?",
        "How dry should paddy be before storage?",
    ],
}


def _secret(name: str) -> str:
    env = os.environ.get(name, "").strip()
    if env:
        return env
    try:
        value = st.secrets.get(name, "")
    except Exception:
        return ""
    return str(value).strip() if value else ""


def llm_options() -> dict[str, LLMConfig]:
    options: dict[str, LLMConfig] = {}
    gemini = _secret("GEMINI_API_KEY")
    openai = _secret("OPENAI_API_KEY")
    if gemini:
        options["Gemini"] = LLMConfig(
            provider="gemini",
            api_key=gemini,
            model=_secret("GEMINI_MODEL") or "gemini-2.5-flash",
        )
    if openai:
        options["OpenAI-compatible"] = LLMConfig(
            provider="openai",
            api_key=openai,
            model=_secret("OPENAI_MODEL") or "gpt-4o-mini",
            base_url=_secret("OPENAI_BASE_URL") or "https://api.openai.com/v1",
        )
    return options


@st.cache_resource
def get_retriever() -> Retriever:
    return Retriever(load_knowledge(ROOT / "knowledge"))


def inject_css() -> None:
    st.markdown(
        """
        <style>
          @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Telugu:wght@400;600;700&family=Source+Sans+3:wght@400;600;700&display=swap');
          html, body, [class*="css"] {
            font-family: "Noto Sans Telugu", "Source Sans 3", "Noto Sans", sans-serif;
          }
          .stApp { background: #f4efe4; color: #1c1917; }
          .block-container { padding-top: 1.1rem; max-width: 1120px; }
          .hero {
            background: linear-gradient(135deg, #1f6b4a 0%, #2f855a 55%, #c9842a 140%);
            color: #fffaf3;
            border-radius: 18px;
            padding: 1.25rem 1.4rem 1.1rem;
            margin-bottom: 0.8rem;
          }
          .hero h1 { margin: 0; font-size: 1.85rem; line-height: 1.35; color: #fffaf3; }
          .hero p { margin: 0.35rem 0 0; color: #f3ead8; font-size: 1.02rem; line-height: 1.55; }
          .disclaimer {
            background: #fff7e8;
            border: 1px solid #e6c98a;
            color: #3f2e12;
            border-radius: 12px;
            padding: 0.75rem 0.9rem;
            font-size: 0.95rem;
            line-height: 1.55;
            margin: 0.2rem 0 0.8rem;
          }
          .check-card {
            background: #fffaf3;
            border: 1px solid #e4d8c4;
            border-radius: 16px;
            padding: 0.9rem 1rem 0.4rem;
          }
          .check-card h3 { margin: 0 0 0.4rem; color: #1f6b4a; font-size: 1.05rem; }
          .check-card li { margin: 0.35rem 0; line-height: 1.45; }
          div.stButton > button {
            border-radius: 999px;
            border: 1px solid #1f6b4a;
            color: #1f6b4a;
            background: #fffaf3;
            text-align: left;
            line-height: 1.35;
          }
          div.stButton > button:hover { background: #1f6b4a; color: white; border-color: #1f6b4a; }
          [data-testid="stSidebar"] { background: #fffaf3; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def enqueue(prompt: str) -> None:
    st.session_state.queued = prompt


def main() -> None:
    st.set_page_config(
        page_title="ఆహార భద్రత సహాయి | Food safety guide",
        page_icon="🍛",
        layout="wide",
    )
    inject_css()
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "queued" not in st.session_state:
        st.session_state.queued = None

    with st.sidebar:
        lang = st.radio("భాష / Language", ["te", "en"], format_func=lambda code: "తెలుగు" if code == "te" else "English")
        copy = UI[lang]
        st.divider()
        options = llm_options()
        mode = st.radio(copy["mode"], ["local", "fluent"], format_func=lambda item: copy[item])
        provider_name = None
        llm = None
        if options:
            st.caption(copy["key_ready"])
            provider_name = st.selectbox(copy["provider"], list(options))
            llm = options[provider_name]
        else:
            st.caption(copy["no_key"])
        use_llm = mode == "fluent" and llm is not None
        if mode == "fluent" and llm is None:
            st.warning(copy["no_key"])
        st.divider()
        st.markdown(f"**{copy['about']}**")
        st.write(copy["about_body"])
        if st.button(copy["clear"]):
            st.session_state.messages = []
            st.session_state.queued = None
            st.rerun()

    copy = UI[lang]
    st.markdown(
        f"<div class='hero'><h1>{copy['title']}</h1><p>{copy['subtitle']}</p><p>{copy['intro']}</p></div>",
        unsafe_allow_html=True,
    )
    st.markdown(f"<div class='disclaimer'>{DISCLAIMER[lang]}</div>", unsafe_allow_html=True)

    chat_col, side_col = st.columns([1.45, 0.7], gap="large")
    with side_col:
        items = "".join(f"<li>{item}</li>" for item in copy["check_items"])
        st.markdown(
            f"<div class='check-card'><h3>{copy['checks']}</h3><ul>{items}</ul></div>",
            unsafe_allow_html=True,
        )
        st.caption("FSSAI · FoSCoS · Schedule 4")

    with chat_col:
        samples_open = not st.session_state.messages
        with st.expander(copy["samples"], expanded=samples_open, key=f"samples-{lang}-{samples_open}"):
            for index, sample in enumerate(SAMPLES[lang]):
                st.button(sample, key=f"sample-{lang}-{index}", on_click=enqueue, args=(sample,))
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                if message["role"] == "assistant":
                    st.caption(message["disclaimer"])
        if not st.session_state.messages:
            st.info(copy["empty"])

    typed = st.chat_input(copy["ask"])
    if typed:
        enqueue(typed)
        st.rerun()

    if st.session_state.queued:
        question = st.session_state.queued
        st.session_state.queued = None
        st.session_state.messages.append({"role": "user", "content": question})
        with st.spinner(copy["working"]):
            result = answer_question(
                question,
                get_retriever(),
                ui_lang=lang,
                llm=llm,
                use_llm=use_llm,
            )
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": result["markdown"],
                "disclaimer": result["disclaimer"],
            }
        )
        st.rerun()


if __name__ == "__main__":
    main()
else:
    # Streamlit executes the file as __main__. Importing for a syntax check should not start the UI.
    pass
