import io
import logging
import re
import wave
from concurrent.futures import ThreadPoolExecutor

from mokiva.config import (
    FALLBACK_TTS_MODEL,
    FALLBACK_TTS_VOICE,
    TRANSCRIBE_MODEL,
    TTS_MAX_CHARS,
    TTS_MODEL,
    TTS_VOICE,
    get_client,
)

logger = logging.getLogger(__name__)


def transcribe(audio_path):
    with open(audio_path, "rb") as f:
        result = get_client("groq").audio.transcriptions.create(model=TRANSCRIBE_MODEL, file=f)
    return result.text


def split_for_tts(text, max_chars=TTS_MAX_CHARS):
    """Pack sentences into chunks of at most max_chars, splitting long sentences on words."""
    pieces = []
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        while len(sentence) > max_chars:
            cut = sentence.rfind(" ", 0, max_chars + 1)
            if cut <= 0:
                cut = max_chars
            pieces.append(sentence[:cut].strip())
            sentence = sentence[cut:].strip()
        if sentence:
            pieces.append(sentence)

    chunks = []
    for piece in pieces:
        if chunks and len(chunks[-1]) + 1 + len(piece) <= max_chars:
            chunks[-1] += " " + piece
        else:
            chunks.append(piece)
    return chunks


def join_wavs(wavs):
    """Concatenate WAV files that share the same format into one WAV."""
    out = io.BytesIO()
    with wave.open(out, "wb") as writer:
        for i, data in enumerate(wavs):
            with wave.open(io.BytesIO(data), "rb") as reader:
                if i == 0:
                    # Groq streams WAVs with a placeholder length in the header (nframes=2**31-1),
                    # so copy the format only and let the writer compute the real length.
                    writer.setnchannels(reader.getnchannels())
                    writer.setsampwidth(reader.getsampwidth())
                    writer.setframerate(reader.getframerate())
                # readframes returns only the audio actually present, not the header's claim
                writer.writeframes(reader.readframes(reader.getnframes()))
    return out.getvalue()


def _orpheus_speech(text):
    response = get_client("groq").audio.speech.create(
        model=TTS_MODEL,
        voice=TTS_VOICE,
        input=text,
        response_format="wav",
    )
    return response.content


def _openai_speech(text):
    response = get_client("openai").audio.speech.create(
        model=FALLBACK_TTS_MODEL,
        voice=FALLBACK_TTS_VOICE,
        input=text,
    )
    return response.content


def text_to_speech(text):
    """Inverse of transcribe: text -> audio bytes for Gradio Audio."""
    if not text or not text.strip():
        return None
    chunks = split_for_tts(text)
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            wavs = list(pool.map(_orpheus_speech, chunks))
        return join_wavs(wavs)
    except Exception as e:
        logger.warning("Groq Orpheus TTS failed (%s), falling back to OpenAI TTS", e)
    try:
        return _openai_speech(text)
    except Exception as e:
        logger.warning("OpenAI TTS failed too (%s), replying without audio", e)
        return None
