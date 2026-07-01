# ✨ VibeBot

A sassy, emoji-loving AI chatbot built with **Streamlit** and **OpenRouter**.

## Features
- 🎨 **Theme picker** — Cyberpunk, Sunset, Ocean, Forest (animated gradients)
- 🔥 **Quick actions** — Roast me, Tell a joke, Fun fact, Story time
- 🖼️ **Image uploads** — auto-switches to a vision model when you attach an image
- 📊 **Token stats** — live prompt / completion / total counters in the sidebar
- 🧹 **Clear chat** — wipes history and resets stats

## Setup

```bash
cd openrouter-ai-chatbot
pip install -r requirements.txt
```

## Run locally

```bash
streamlit run app.py
```

Then open http://localhost:8501.

## Deploy on Streamlit Community Cloud (free)

1. Push this folder to a public GitHub repo.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **New app** → pick the repo → main file = `app.py`.
4. Open **Advanced settings → Secrets** and add:
   ```
   OPENROUTER_API_KEY = ""
   ```
5. Hit **Deploy**. That's it — you'll get a public URL 🎉

## Models
- Text: `openai/gpt-oss-20b:free`
- Vision (auto-used on image upload): `google/gemini-2.0-flash-exp:free`

You can swap these in `app.py` if you want to try other free models on OpenRouter.
