"""KYC Circular Desk - a training robot for bank staff, built with Python, LangChain and Streamlit.

Answers every question on the Reserve Bank of India (Commercial Banks - Know Your Customer) Directions, 2025,
and shows the exact paragraph behind each answer.
"""
import html
from pathlib import Path

import streamlit as st

from engine import BOOK_TITLE, BOOK_URL, CARDS, CHUNKS, SOURCE, SOURCE_URL, answer

HERE = Path(__file__).parent
st.set_page_config(page_title="KYC Circular Desk", page_icon="🤖", layout="wide", initial_sidebar_state="auto")

st.markdown("""
<style>
  .block-container {max-width: 980px; padding-top: 1.6rem;}
  [data-testid="stSidebar"] {background: #0D2038;}
  [data-testid="stSidebar"] * {color: #E8EEF6 !important;}
  [data-testid="stSidebar"] a {color: #F0B33A !important;}
  [data-testid="stSidebar"] .stButton button {background: transparent; border: 1px solid #2E4A72; color: #E8EEF6 !important;
      text-align: left; width: 100%; font-size: 0.85rem; padding: 0.35rem 0.6rem;}
  [data-testid="stSidebar"] .stButton button:hover {border-color: #F0B33A;}
  [data-testid="stSidebar"] [data-testid="stLinkButton"] a {background: #F0B33A !important; border: 0 !important; font-weight: 700;}
  [data-testid="stSidebar"] [data-testid="stLinkButton"] a, [data-testid="stSidebar"] [data-testid="stLinkButton"] a * {color: #0D2038 !important;}
  .hero a.bk {color: #F0B33A; font-weight: 600; text-decoration: none; font-size: .85rem;}
  .hero {background: linear-gradient(120deg, #0D2038 0%, #17345C 100%); color: #fff; border-radius: 14px;
         padding: 1.3rem 1.5rem 1.1rem; margin-bottom: 1rem;}
  .hero h1 {font-size: 1.85rem; margin: 0 0 .25rem; color: #fff;}
  .hero p {margin: 0; color: #C5D2E4; font-size: 1rem;}
  .chip {display: inline-block; background: rgba(240,179,58,.15); color: #F0B33A; border: 1px solid rgba(240,179,58,.45);
         border-radius: 999px; padding: 2px 10px; font-size: .75rem; margin: .55rem .35rem 0 0;}
  .ans-title {font-weight: 700; font-size: 1.05rem; color: #0D2038; margin-bottom: .2rem;}
  .qpart {font-size: .8rem; color: #6A7891; margin-bottom: .15rem;}
  .conf {font-size: .72rem; border-radius: 999px; padding: 1px 8px; margin-left: 6px; vertical-align: middle;}
  .conf-high {background: #E3F4EA; color: #1E7A45;} .conf-medium {background: #FFF4DB; color: #8A6100;}
  .conf-low {background: #FDE8E8; color: #9B2C2C;}
  .quote {border-left: 3px solid #C9971C; background: #FBF8F1; padding: .6rem .8rem; font-size: .86rem; white-space: pre-wrap;
          color: #2B3A55; border-radius: 0 6px 6px 0;}
  .bookbar {background: #fff; border: 1px solid #E2E8F0; border-left: 5px solid #C9971C; border-radius: 10px;
            padding: .8rem 1rem; margin-top: 1.2rem; font-size: .92rem;}
  .bookbar a {color: #0D2038; font-weight: 700;}
  .footnote {font-size: .75rem; color: #7A879C; margin-top: 1.4rem;}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ sidebar: the book
with st.sidebar:
    st.image(str(HERE / "assets" / "book_cover.jpg"), width="stretch")
    st.markdown(f"### {BOOK_TITLE}")
    st.markdown("**This desk was built by a banker, in Python.** The book teaches that Python from the first line, "
                "with examples from real bank work. No coding background needed.")
    st.link_button("📘 Order the printed copy (India)", BOOK_URL, width="stretch")
    st.markdown("<small>Book 1 of the <i>Bankers and Finance Professionals</i> series by Pushpraj Singh</small>", unsafe_allow_html=True)
    st.divider()
    st.markdown("**Try asking**")
    SAMPLES = ["Is Aadhaar mandatory for KYC?", "How often is re-KYC due for a high-risk customer?",
               "Can a person with no ID open an account?", "What are the rules for a PEP's account?",
               "Who is a beneficial owner in a partnership?", "What is video KYC?",
               "What is a small account and who won the World Cup?", "Can my dog open a bank account?"]
    for s in SAMPLES:
        if st.button(s, key="s_" + s):
            st.session_state.pending = s
    st.divider()
    if st.button("🧹 Clear the conversation"):
        st.session_state.history = []

# ------------------------------------------------------------------ header
st.markdown(f"""
<div class="hero">
  <h1>🤖 KYC Circular Desk</h1>
  <p>A training robot that answers your staff's questions on RBI's KYC Directions for commercial banks, and shows the exact paragraph behind every answer.</p>
  <span class="chip">RBI KYC Directions, 2025 · updated 27 Nov 2026</span>
  <span class="chip">{len(CHUNKS)} paragraph pieces · {len(CARDS)} answer cards</span>
  <span class="chip">Python · LangChain · Streamlit</span>
  <div style="margin-top:.6rem"><a class="bk" href="{BOOK_URL}" target="_blank">📘 Built by the author of <i>{BOOK_TITLE}</i>: get the printed copy →</a></div>
</div>
""", unsafe_allow_html=True)

if "history" not in st.session_state:
    st.session_state.history = []

def render_reply(result):
    parts = result["parts"]
    for i, p in enumerate(parts):
        if result.get("multi"):
            st.markdown(f'<div class="qpart">Part {i + 1}: “{html.escape(p.get("question", ""))}”</div>', unsafe_allow_html=True)
        conf = p.get("confidence")
        badge = {"high": "exact answer", "medium": "closest provision", "low": "check with care"}.get(conf, "")
        badge_html = f'<span class="conf conf-{conf}">{badge}</span>' if badge else ""
        st.markdown(f'<div class="ans-title">{html.escape(p["title"])}{badge_html}</div>', unsafe_allow_html=True)
        st.markdown(p["answer"], unsafe_allow_html=True)
        for r in p.get("refs", []):
            with st.expander(f"📜 From the Direction: {r['ref']}"):
                st.markdown(f'<div class="quote">{html.escape(r["text"])}</div>', unsafe_allow_html=True)
        if i < len(parts) - 1:
            st.divider()

# replay the conversation
for turn in st.session_state.history:
    with st.chat_message("user", avatar="🧑‍💼"):
        st.markdown(html.escape(turn["q"]))
    with st.chat_message("assistant", avatar="🤖"):
        render_reply(turn["a"])

if not st.session_state.history:
    with st.chat_message("assistant", avatar="🤖"):
        st.markdown("**Namaste!** Ask me anything about KYC, the way you'd ask a senior at the branch. "
                    "Try two questions in one message, a tricky one, or even a silly one: I'll always reply, and I'll show the paragraph when the answer comes from the circular.")

q = st.chat_input("Ask a KYC question… e.g. Which documents are accepted as ID proof?")
if st.session_state.get("pending"):
    q = st.session_state.pop("pending")
if q:
    with st.chat_message("user", avatar="🧑‍💼"):
        st.markdown(html.escape(q))
    result = answer(q)
    with st.chat_message("assistant", avatar="🤖"):
        render_reply(result)
    st.session_state.history.append({"q": q, "a": result})

st.markdown(f"""
<div class="bookbar">💡 <b>Want to build a desk like this for your own bank?</b> The Python behind it is taught step by step in
<a href="{BOOK_URL}" target="_blank">{BOOK_TITLE}</a>: every example from a bank, no coding background needed.</div>
<div class="footnote">Training aid only, not legal advice. Answers come from the <a href="{SOURCE_URL}" target="_blank">{html.escape(SOURCE)}</a>;
always check the current official text and your bank's KYC policy. No language model writes these answers: every reply on the circular quotes its paragraph.
Please do not type real customer data.</div>
""", unsafe_allow_html=True)
