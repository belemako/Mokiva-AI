import io
import wave
from types import SimpleNamespace

import pytest

from mokiva import audio as audio_module


def make_wav(frames, rate=24000):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(frames)
    return buf.getvalue()


class FakeSpeechClient:
    def __init__(self, fail=False):
        self.fail = fail
        self.inputs = []
        self.audio = SimpleNamespace(speech=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        if self.fail:
            raise RuntimeError("model_terms_required")
        self.inputs.append(kwargs["input"])
        return SimpleNamespace(content=make_wav(b"\x01\x00" * len(kwargs["input"])))


def test_split_keeps_short_text_whole():
    assert audio_module.split_for_tts("Good answer. Next question?") == ["Good answer. Next question?"]


def test_split_respects_limit_and_keeps_all_words():
    text = " ".join(f"Sentence number {i} has a few words in it." for i in range(20))
    chunks = audio_module.split_for_tts(text, max_chars=60)
    assert all(len(c) <= 60 for c in chunks)
    assert " ".join(chunks).split() == text.split()


def test_split_breaks_long_sentence_without_punctuation():
    text = "word " * 100
    chunks = audio_module.split_for_tts(text, max_chars=50)
    assert all(len(c) <= 50 for c in chunks)
    assert " ".join(chunks).split() == text.split()


def test_join_wavs_concatenates_frames():
    joined = audio_module.join_wavs([make_wav(b"\x01\x00" * 3), make_wav(b"\x02\x00" * 5)])
    with wave.open(io.BytesIO(joined)) as w:
        assert w.getnframes() == 8
        assert w.getframerate() == 24000


def test_join_wavs_handles_streaming_header_with_placeholder_length():
    # Groq returns WAVs whose header claims 2**31-1 frames
    def streaming_wav(frames):
        data = bytearray(make_wav(frames))
        data[4:8] = (0x7FFFFFFF).to_bytes(4, "little")
        data[40:44] = (0x7FFFFFFF).to_bytes(4, "little")
        return bytes(data)

    joined = audio_module.join_wavs([streaming_wav(b"\x01\x00" * 3), streaming_wav(b"\x02\x00" * 5)])
    with wave.open(io.BytesIO(joined)) as w:
        assert w.getnframes() == 8


@pytest.mark.parametrize("text", ["", "   ", None])
def test_text_to_speech_empty(text):
    assert audio_module.text_to_speech(text) is None


def test_text_to_speech_uses_orpheus_in_chunks(monkeypatch):
    groq = FakeSpeechClient()
    monkeypatch.setattr(audio_module, "get_client", lambda provider: groq)
    monkeypatch.setattr(audio_module.split_for_tts, "__defaults__", (20,))

    text = "First sentence. Second sentence. Third one."
    result = audio_module.text_to_speech(text)

    assert groq.inputs == audio_module.split_for_tts(text)
    assert len(groq.inputs) > 1
    with wave.open(io.BytesIO(result)) as w:
        assert w.getnframes() == sum(len(c) for c in groq.inputs)


def test_text_to_speech_falls_back_to_openai(monkeypatch):
    clients = {"groq": FakeSpeechClient(fail=True), "openai": FakeSpeechClient()}
    monkeypatch.setattr(audio_module, "get_client", lambda provider: clients[provider])

    assert audio_module.text_to_speech("Hello there.")
    assert clients["openai"].inputs == ["Hello there."]


def test_text_to_speech_returns_none_when_both_fail(monkeypatch):
    monkeypatch.setattr(audio_module, "get_client", lambda provider: FakeSpeechClient(fail=True))
    assert audio_module.text_to_speech("Hello there.") is None
