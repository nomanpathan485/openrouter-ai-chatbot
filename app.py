"""
VibeBot — a sassy, emoji-loving chatbot powered by OpenRouter, served with Streamlit.
Run locally:    streamlit run app.py
Deploy:         push to GitHub, then connect the repo at https://share.streamlit.io
"""

import base64
import os
from io import BytesIO
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv
from PIL import Image, ImageOps

# ---------------------------------------------------------------------------
# Logo / favicon (PNG rendered from assets/logo.svg at build time)
# ---------------------------------------------------------------------------
ASSETS = Path(__file__).parent / "assets"


def file_to_data_url(path: Path) -> str:
    """Read a small file and return a base64 data: URL — used to embed
    images into Streamlit's page_config and HTML without a static server."""
    mime = "image/png" if path.suffix.lower() == ".png" else "image/svg+xml"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


favicon_url = file_to_data_url(ASSETS / "favicon.png")
logo_url = file_to_data_url(ASSETS / "logo.png")

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
# Explicitly load .env from the script directory so the key is found
# regardless of the cwd Streamlit was launched from.
load_dotenv(dotenv_path=Path(__file__).parent / ".env")
API_KEY = os.getenv("OPENROUTER_API_KEY")
URL = "https://openrouter.ai/api/v1/chat/completions"

TEXT_MODEL = "openai/gpt-oss-20b:free"
VISION_MODEL = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free"

SYSTEM_PROMPT = (
    "You are VibeBot, a chaotic-good AI best friend 😎🔥. "
    "You reply with high energy, crack jokes, use emojis liberally, and never start with "
    "'As an AI...' or 'I cannot'. Keep replies short and punchy unless the user explicitly "
    "asks for detail. Be playful, a little sassy, and genuinely helpful."
)

st.set_page_config(
    page_title="VibeBot — AI Chat",
    page_icon=favicon_url,
    layout="centered",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Professional dark theme (single, opinionated look)
# ---------------------------------------------------------------------------
def theme_css() -> str:
    return """
    <style>
    :root {
        --bg: #0b0d10;
        --panel: #14171c;
        --panel-2: #1b1f26;
        --border: #2a2f38;
        --text: #e6e8eb;
        --muted: #8a93a0;
        --accent: #4f8cff;
        --accent-2: #6aa3ff;
    }
    html, body, .stApp { background: var(--bg) !important; color: var(--text) !important; }
    [data-testid="stSidebar"] {
        background: var(--panel) !important;
        border-right: 1px solid var(--border);
    }
    [data-testid="stSidebar"] * { color: var(--text) !important; }
    h1, h2, h3 { color: var(--text) !important; font-weight: 600; letter-spacing: -0.01em; }
    .stCaption, small, .stMarkdown small { color: var(--muted) !important; }

    /* Chat bubbles */
    .stChatMessage {
        background: var(--panel) !important;
        border: 1px solid var(--border) !important;
        border-radius: 12px !important;
        padding: 14px 18px !important;
        margin: 10px 0 !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.25);
    }
    [data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatarUser"]) {
        background: var(--panel-2) !important;
        border-left: 3px solid var(--accent) !important;
    }

    /* Buttons */
    .stButton>button {
        background: var(--panel-2) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
        padding: 8px 14px !important;
        transition: all 0.15s ease !important;
    }
    .stButton>button:hover {
        background: var(--panel) !important;
        border-color: var(--accent) !important;
        color: var(--accent-2) !important;
    }
    .stButton>button:focus { box-shadow: 0 0 0 2px rgba(79,140,255,0.3) !important; }

    /* Chat input */
    .stChatInput input {
        background: var(--panel) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
    }
    .stChatInput input:focus { border-color: var(--accent) !important; }

    /* File uploader */
    [data-testid="stFileUploader"] section {
        background: var(--panel) !important;
        border: 1px dashed var(--border) !important;
        border-radius: 10px !important;
    }
    [data-testid="stFileUploader"] small { color: var(--muted) !important; }

    /* Selectbox */
    .stSelectbox div[data-baseweb="select"] {
        background: var(--panel-2) !important;
        border-color: var(--border) !important;
    }

    /* Stat cards */
    .stat-card {
        background: var(--panel-2);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 12px 14px;
        margin: 6px 0;
    }
    .stat-label { color: var(--muted); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; }
    .stat-value { color: var(--text); font-size: 1.25rem; font-weight: 600; margin-top: 2px; }

    /* Header strip */
    .brand {
        display: flex; align-items: center; gap: 12px;
        padding: 4px 0 14px 0;
        border-bottom: 1px solid var(--border);
        margin-bottom: 16px;
    }
    .brand-logo { width: 36px; height: 36px; border-radius: 8px; }
    .brand-name { font-size: 1.2rem; font-weight: 600; color: var(--text); letter-spacing: -0.01em; }
    .brand-sub { font-size: 0.85rem; color: var(--muted); margin-left: auto; }

    /* Quick-action row */
    .quick-row { display: flex; gap: 8px; flex-wrap: wrap; margin: 4px 0 12px 0; }
    .quick-chip {
        background: var(--panel-2);
        border: 1px solid var(--border);
        color: var(--text);
        padding: 6px 12px;
        border-radius: 999px;
        font-size: 0.85rem;
        cursor: pointer;
    }
    </style>
    """


st.markdown(theme_css(), unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
if "stats" not in st.session_state:
    st.session_state.stats = {"prompt": 0, "completion": 0, "total": 0, "turns": 0}
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None
if "pending_image_b64" not in st.session_state:
    st.session_state.pending_image_b64 = None
if "pending_image_thumb" not in st.session_state:
    st.session_state.pending_image_thumb = None
if "last_image_bytes" not in st.session_state:
    st.session_state.last_image_bytes = None

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Settings")

    with st.expander("Model", expanded=True):
        st.caption(f"**Text:** `{TEXT_MODEL}`")
        st.caption(f"**Vision:** `{VISION_MODEL}`")
        st.caption("Vision model activates when an image is attached.")

    if st.button("🧹 Clear chat", use_container_width=True):
        st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        st.session_state.stats = {"prompt": 0, "completion": 0, "total": 0, "turns": 0}
        st.session_state.pending_prompt = None
        st.session_state.pending_image_b64 = None
        st.session_state.pending_image_thumb = None
        st.session_state.last_image_bytes = None
        st.rerun()

    st.markdown("### 📊 Session")
    s = st.session_state.stats
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">Turns</div>
            <div class="stat-value">{s['turns']}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Prompt tokens</div>
            <div class="stat-value">{s['prompt']:,}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Completion tokens</div>
            <div class="stat-value">{s['completion']:,}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Total tokens</div>
            <div class="stat-value">{s['total']:,}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="brand">
        <img class="brand-logo" src="{logo_url}" alt="VibeBot">
        <div class="brand-name">VibeBot</div>
        <div class="brand-sub">AI Chat</div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption("Your sassy, emoji-loving AI best friend. Ask anything, drop a picture, or pick a vibe below.")

# ---------------------------------------------------------------------------
# Quick actions
# ---------------------------------------------------------------------------
qc1, qc2, qc3, qc4 = st.columns(4)
if qc1.button("🔥 Roast me", use_container_width=True):
    st.session_state.pending_prompt = "Roast me brutally but lovingly. Don't hold back 🔥"
    st.rerun()
if qc2.button("😂 Joke", use_container_width=True):
    st.session_state.pending_prompt = "Tell me a fresh joke, no clichés 😂"
    st.rerun()
if qc3.button("💡 Fun fact", use_container_width=True):
    st.session_state.pending_prompt = "Drop a wild fun fact I probably don't know 💡"
    st.rerun()
if qc4.button("📖 Story", use_container_width=True):
    st.session_state.pending_prompt = (
        "Start a short adventure story in 4-5 lines. I'll say 'continue' to keep it going 📖"
    )
    st.rerun()

# ---------------------------------------------------------------------------
# Image upload (inline, next to the chat input — ChatGPT style)
# ---------------------------------------------------------------------------
# The popover holds the file uploader. Clicking `+` opens it.
attach_popover = st.popover("➕", use_container_width=False, help="Attach an image")
with attach_popover:
    st.markdown("**Attach an image**")
    st.caption("Routes your next message to the vision model.")
    pop_uploaded = st.file_uploader(
        "Choose an image",
        type=["png", "jpg", "jpeg", "webp"],
        key="inline_image_uploader",
        label_visibility="collapsed",
    )
    if pop_uploaded is not None:
        # persist the upload in session state so it survives the rerun
        # triggered by st.chat_input
        try:
            _img = Image.open(pop_uploaded)
            _img = ImageOps.exif_transpose(_img).convert("RGB")
            max_side = 1024
            if max(_img.size) > max_side:
                _img.thumbnail((max_side, max_side), Image.LANCZOS)
            _buf = BytesIO()
            _img.save(_buf, format="JPEG", quality=85)
            st.session_state.pending_image_b64 = base64.b64encode(_buf.getvalue()).decode("utf-8")
            st.session_state.pending_image_thumb = _img
        except Exception as e:
            st.error(f"Couldn't read that image: `{e}`")

# Image preview chip (shown only when an image is attached)
if st.session_state.get("pending_image_b64"):
    chip_l, chip_r = st.columns([0.92, 0.08])
    with chip_l:
        st.image(
            st.session_state.pending_image_thumb,
            caption="📎 Image attached — will be sent with your next message",
            use_container_width=False,
            width=160,
        )
    with chip_r:
        if st.button("✕", help="Remove image", key="remove_image"):
            st.session_state.pending_image_b64 = None
            st.session_state.pending_image_thumb = None
            st.rerun()

# ---------------------------------------------------------------------------
# Chat history
# ---------------------------------------------------------------------------
for msg in st.session_state.messages[1:]:
    role = msg["role"]
    content = msg["content"]
    with st.chat_message(role):
        # vision messages store a list of parts; pull the text for display
        if isinstance(content, list):
            for part in content:
                if part.get("type") == "text":
                    st.markdown(part.get("text", ""))
        else:
            st.markdown(content)

# ---------------------------------------------------------------------------
# API call
# ---------------------------------------------------------------------------
def call_openrouter(history: list[dict], model: str) -> dict:
    if not API_KEY:
        raise RuntimeError(
            "OPENROUTER_API_KEY is not set. Add it to a .env file next to app.py "
            "or set the environment variable, then restart Streamlit."
        )
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        # OpenRouter recommends these for app attribution / ranking
        "HTTP-Referer": "https://github.com/nomanpathan485/openrouter-ai-chatbot",
        "X-Title": "VibeBot",
    }
    payload = {"model": model, "messages": history}
    resp = requests.post(URL, headers=headers, json=payload, timeout=60)
    # Always raise with a readable body so a 401/429 shows up clearly in the UI
    try:
        resp.raise_for_status()
    except requests.HTTPError:
        raise RuntimeError(
            f"OpenRouter {resp.status_code}: {resp.text[:400]}"
        ) from None
    return resp.json()


# Pick up text from chat_input OR a quick-action button
user_text = st.chat_input("Message VibeBot…")
if st.session_state.pending_prompt:
    user_text = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if user_text:
    pending_b64 = st.session_state.pop("pending_image_b64", None)
    pending_thumb = st.session_state.pop("pending_image_thumb", None)

    if pending_b64 is not None:
        user_content = [
            {"type": "text", "text": user_text},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{pending_b64}"}},
        ]
        chosen_model = VISION_MODEL
    else:
        user_content = user_text
        chosen_model = TEXT_MODEL

    st.session_state.messages.append({"role": "user", "content": user_content})

    with st.chat_message("user"):
        st.markdown(user_text)
        if pending_b64 is not None and pending_thumb is not None:
            st.image(pending_thumb, width=180)
            st.caption(f"🖼️ Routed to `{chosen_model}`")

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                data = call_openrouter(st.session_state.messages, chosen_model)
                reply = data["choices"][0]["message"]["content"]
                usage = data.get("usage", {}) or {}
                st.session_state.stats["prompt"] += int(usage.get("prompt_tokens", 0) or 0)
                st.session_state.stats["completion"] += int(usage.get("completion_tokens", 0) or 0)
                st.session_state.stats["total"] += int(usage.get("total_tokens", 0) or 0)
                st.session_state.stats["turns"] += 1
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except requests.HTTPError as e:
                st.error(f"API error ({e.response.status_code}): `{e.response.text[:200]}`")
            except RuntimeError as e:
                st.error(f"⚠️ {e}")
            except Exception as e:
                st.error(f"Something broke: `{e}`")
