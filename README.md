---
title: Mokiva AI
emoji: 🎤
colorFrom: indigo
colorTo: blue
sdk: gradio
sdk_version: 5.49.1
app_file: app.py
pinned: false
short_description: AI mock interview coach with voice input and spoken feedback
---

# Mokiva AI

[![tests](https://github.com/belemako/Mokiva-AI/actions/workflows/tests.yml/badge.svg)](https://github.com/belemako/Mokiva-AI/actions/workflows/tests.yml)

An AI mock interview coach that helps you practice technical interviews for software and AI engineering roles.

Mokiva runs a realistic interview session: it asks one question at a time, gives short feedback on your answer, then continues with the next question. You can reply by typing or by speaking. When you answer by voice, the coach speaks its feedback back.

![Mokiva AI screenshot](docs/screenshot.png)

## Features

- **Mock interview coaching** — technical questions with concise, practical feedback
- **Role-specific interviews** — paste a job description to get questions based on the role's responsibilities and tech stack
- **Multi-model support** — switch between OpenAI, Gemini, and Groq models
- **Streaming replies** — coach responses appear as they are generated
- **Text and voice input** — type answers or record with your microphone
- **Speech transcription** — voice answers transcribed with Whisper via Groq
- **Spoken feedback** — microphone answers get a spoken coach reply (OpenAI text-to-speech)
- **Restart button** — clear the conversation and start over, keeping your model and job description

## Getting started

### Prerequisites

- Python 3.10+
- API keys for the models you want to use (OpenAI, Google Gemini, and/or Groq)

### Setup

1. Clone the repo and open the project folder:

```bash
git clone https://github.com/belemako/Mokiva-AI.git
cd Mokiva-AI
```

2. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

3. Add your API keys to a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_key
GOOGLE_API_KEY=your_google_key
GROQ_API_KEY=your_groq_key
```

4. Start the app:

```bash
python app.py
```

Then open http://127.0.0.1:7860 in your browser.

Voice input needs a Groq key (Whisper). Spoken replies use Groq Orpheus TTS, which requires your Groq org admin to accept the model terms once in the [Groq playground](https://console.groq.com/playground?model=canopylabs%2Forpheus-v1-english). If Orpheus is unavailable, replies fall back to OpenAI TTS, which needs an OpenAI key.

## How to use

1. Pick a model from the dropdown.
2. (Optional) Paste a job description into the position description box for role-specific questions. Leave it empty for a general interview.
3. Start the interview by sending your first message in the chat (for example, "I'm ready").
4. Answer by typing in the text box, or record with the microphone.
5. Review the coach’s feedback. Typed answers stay as text. Recorded answers also play the reply aloud.
6. Continue with the next question, or ask to stop whenever you want to end the session.
7. Click **Restart interview** to clear the chat and begin a new session.

## Running the tests

The tests use a fake model client, so they need no API keys or network access.

```bash
pip install -r requirements-dev.txt
pytest
```

## Deploying to Hugging Face Spaces

This repo is ready to run as a [Gradio Space](https://huggingface.co/docs/hub/spaces-sdks-gradio). The YAML block at the top of this README is the Space configuration.

1. Create a new Space on Hugging Face and choose the **Gradio** SDK.
2. In the Space **Settings → Variables and secrets**, add `OPENAI_API_KEY`, `GOOGLE_API_KEY`, and `GROQ_API_KEY` as secrets.
3. Push this repo to the Space:

```bash
git remote add space https://huggingface.co/spaces/<your-username>/mokiva-ai
git push space main
```

The Space installs `requirements.txt` and runs `app.py`. Note that a public Space uses your API keys for every visitor.

## Project structure

```
Mokiva-AI/
├── app.py                 # Entry point: builds and launches the Gradio app
├── mokiva/
│   ├── config.py          # API keys, model list, lazily created clients
│   ├── prompts.py         # Interview coach system prompts
│   ├── audio.py           # Speech-to-text (Whisper) and text-to-speech
│   ├── chat.py            # Chat handlers and streaming model calls
│   └── ui.py              # Gradio layout and event wiring
├── tests/                 # pytest tests (no API keys needed)
├── docs/screenshot.png
├── mock_interview.ipynb   # Original prototype notebook
├── requirements.txt       # App dependencies
└── requirements-dev.txt   # App + test dependencies
```

## Tech stack

- [OpenAI](https://openai.com/) / Gemini / Groq (OpenAI-compatible APIs)
- [Gradio](https://www.gradio.app/) for the chat UI
- Whisper (`whisper-large-v3` via Groq) for audio transcription
- Groq Orpheus text-to-speech (`canopylabs/orpheus-v1-english`) for spoken coach replies, with OpenAI `gpt-4o-mini-tts` as a fallback
- `python-dotenv` for API key management
- `pytest` and GitHub Actions for testing
