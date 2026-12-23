import os
from functools import lru_cache

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)

PROVIDERS = {
    "openai": {"api_key_env": "OPENAI_API_KEY", "base_url": None},
    "gemini": {
        "api_key_env": "GOOGLE_API_KEY",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
    },
    "groq": {"api_key_env": "GROQ_API_KEY", "base_url": "https://api.groq.com/openai/v1"},
}

# model name -> provider whose OpenAI-compatible client serves it
MODELS = {
    "gpt-6-luna": "openai",
    "gemini-3.1-flash-lite": "gemini",
    "llama-3.3-70b-versatile": "groq",
}
DEFAULT_MODEL = "gemini-3.1-flash-lite"

TRANSCRIBE_MODEL = "whisper-large-v3"
# Groq Orpheus: WAV only, max 200 characters per request
TTS_MODEL = "canopylabs/orpheus-v1-english"
TTS_VOICE = "troy"
TTS_MAX_CHARS = 200
# used when Orpheus fails (e.g. terms not yet accepted in the Groq console)
FALLBACK_TTS_MODEL = "gpt-4o-mini-tts"
FALLBACK_TTS_VOICE = "onyx"


@lru_cache(maxsize=None)
def get_client(provider):
    """Create clients lazily so the app (and tests) can import without every key set."""
    settings = PROVIDERS[provider]
    return OpenAI(api_key=os.getenv(settings["api_key_env"]), base_url=settings["base_url"])


def client_for_model(model_name):
    return get_client(MODELS[model_name])
