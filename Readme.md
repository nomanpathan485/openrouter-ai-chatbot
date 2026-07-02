# ✨ VibeBot

> **🌐 Live app:** https://openrouter-ai-chatbot.streamlit.app

A sassy, emoji-loving AI chatbot built with **Streamlit** and **OpenRouter**.
Ask anything, drop in a picture, or hit one of the quick-action chips to get
a roast / joke / fun fact / story.

## Features

- 💬 **Chat with any OpenRouter model** — text out of the box
- 🖼️ **Image uploads** — auto-routes your next message to a vision model
- 🔥 **Quick actions** — one-click chips for *Roast me*, *Joke*, *Fun fact*, *Story*
- 🎨 **Polished dark theme** — opinionated, no theme-picker clutter
- 📊 **Live token stats** — prompt / completion / total counters in the sidebar
- 🧹 **Clear chat** — wipes history and resets stats
- 📎 **Inline image attach** — `+` popover next to the chat input, with preview & remove

## Tech stack

- [Streamlit](https://streamlit.io/) — the UI
- [OpenRouter](https://openrouter.ai/) — one API, many models (free tier supported)
- `requests` — minimal HTTP client (no SDK lock-in)
- `Pillow` — image resize / base64 encoding for the vision flow

## Setup

```bash
git clone https://github.com/nomanpathan485/openrouter-ai-chatbot.git
cd openrouter-ai-chatbot
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

Get a key at https://openrouter.ai/keys (free tier works).

## Run locally

```bash
streamlit run app.py
```

Then open http://localhost:8501.

## Deploy on Streamlit Community Cloud (free)

**🚀 Live demo:** https://openrouter-ai-chatbot.streamlit.app

1. Push this folder to a public GitHub repo.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **New app** → pick the repo → main file = `app.py`.
4. Open **Advanced settings → Secrets** and add:
   ```toml
   OPENROUTER_API_KEY = "sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
   ```
5. Hit **Deploy**. That's it — you'll get a public URL like `https://<your-app>.streamlit.app` 🎉

> ℹ️ The API key is loaded from `.env` locally and from **Streamlit Secrets** in
> the cloud. It's never committed to the repo (see `.gitignore`).

## Models

Configured in `app.py`:

- **Text:** `openai/gpt-oss-20b:free`
- **Vision** (auto-used when an image is attached): `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`

Swap either string for any other model listed at https://openrouter.ai/models.
Free `:free` models are best-effort — if one goes down, just pick another from
the OpenRouter catalog and re-push.

## Project layout

```
openrouter-ai-chatbot/
├── app.py              # the entire Streamlit app
├── requirements.txt    # streamlit, requests, python-dotenv, Pillow
├── .env                # your OPENROUTER_API_KEY (gitignored)
├── .gitignore
├── Readme.md
└── assets/
    ├── favicon.png
    ├── logo.png
    ├── logo.svg
    └── logo-mark.svg
```

## Notes

- Chat history is **per browser session** — Streamlit stores it in
  `st.session_state`, so closing the tab wipes it. Use the 🧹 button to clear
  manually.
- Free-tier models can occasionally return **429 (rate-limited)** or **5xx**
  errors. The app surfaces the actual response body in the chat so you can
  tell rate-limit blips from real config issues.
- Token stats are estimated from OpenRouter's `usage` field — they're
  cumulative for the current session only.
