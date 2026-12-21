# Mokiva AI

An AI mock interview coach that helps you practice technical interviews for software and AI engineering roles.

Mokiva runs a realistic interview session: it asks one question at a time, gives short feedback on your answer, then continues with the next question. You can reply by typing or by speaking. When you answer by voice, the coach speaks its feedback back.

## Features

- **Mock interview coaching** — technical questions with concise, practical feedback
- **Role-specific interviews** — paste a job description to get questions based on the role's responsibilities and tech stack
- **Multi-model support** — switch between OpenAI, Gemini, and Groq models
- **Streaming replies** — coach responses appear as they are generated
- **Text and voice input** — type answers or record with your microphone
- **Speech transcription** — voice answers transcribed with Whisper via Groq
- **Spoken feedback** — microphone answers get a spoken coach reply (OpenAI text-to-speech)
- **Restart button** — clear the conversation and start over, keeping your model and job description
- **Gradio UI** — simple chat interface for interview practice

## Getting started

### Prerequisites

- Python 3.10+
- API keys for the models you want to use (OpenAI, Google Gemini, and/or Groq)

### Setup

1. Clone the repo and open the project folder.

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

4. Open and run `mock_interview.ipynb` (or launch the Gradio app from the notebook cells). The UI opens in your browser.

Voice input needs a Groq key (Whisper). Spoken replies need an OpenAI key, even when the interview model is Gemini or Groq.

## How to use

1. Pick a model from the dropdown.
2. (Optional) Paste a job description into the position description box for role-specific questions. Leave it empty for a general interview.
3. Start the interview by sending your first message in the chat (for example, "I'm ready").
4. Answer by typing in the text box, or record with the microphone.
5. Review the coach’s feedback. Typed answers stay as text. Recorded answers also play the reply aloud.
6. Continue with the next question, or ask to stop whenever you want to end the session.
7. Click **Restart interview** to clear the chat and begin a new session.

## Project structure

```
Mokiva-AI/
├── mock_interview.ipynb   # Prototype: Gradio UI + interview logic
├── requirements.txt       # Python dependencies
└── README.md
```

## Tech stack

- [OpenAI](https://openai.com/) / Gemini / Groq (OpenAI-compatible APIs)
- [Gradio](https://www.gradio.app/) for the chat UI
- Whisper (`whisper-large-v3` via Groq) for audio transcription
- OpenAI text-to-speech (`gpt-4o-mini-tts`) for spoken coach replies
- `python-dotenv` for API key management
