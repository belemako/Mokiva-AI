from mokiva.config import TRANSCRIBE_MODEL, TTS_MODEL, TTS_VOICE, get_client


def transcribe(audio_path):
    with open(audio_path, "rb") as f:
        result = get_client("groq").audio.transcriptions.create(model=TRANSCRIBE_MODEL, file=f)
    return result.text


def text_to_speech(text):
    """Inverse of transcribe: text -> audio bytes for Gradio Audio."""
    if not text:
        return None
    # OpenAI TTS (Groq Orpheus requires accepting terms in their console)
    response = get_client("openai").audio.speech.create(
        model=TTS_MODEL,
        voice=TTS_VOICE,
        input=text,
    )
    return response.content
