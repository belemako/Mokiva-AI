from types import SimpleNamespace

import pytest

from mokiva import chat as chat_module
from mokiva.prompts import SYSTEM_MESSAGE


def make_chunk(text):
    return SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=text))])


class FakeClient:
    """Mimics client.chat.completions.create(stream=True) and records the call."""

    def __init__(self, pieces):
        self.pieces = pieces
        self.calls = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return iter([make_chunk(p) for p in self.pieces] + [SimpleNamespace(choices=[])])


@pytest.fixture
def fake_client(monkeypatch):
    client = FakeClient(["Good ", "answer. ", "Next question?"])
    monkeypatch.setattr(chat_module, "client_for_model", lambda model_name: client)
    return client


@pytest.fixture
def tts_calls(monkeypatch):
    calls = []

    def fake_tts(text):
        calls.append(text)
        return b"audio-bytes"

    monkeypatch.setattr(chat_module, "text_to_speech", fake_tts)
    return calls


def test_put_message_in_chatbot_appends_user_message():
    box, history = chat_module.put_message_in_chatbot("Hi", [])
    assert box == ""
    assert history == [{"role": "user", "content": "Hi"}]


def test_put_audio_in_chatbot_transcribes(monkeypatch):
    monkeypatch.setattr(chat_module, "transcribe", lambda path: "  my answer  ")
    audio, history = chat_module.put_audio_in_chatbot("clip.wav", [])
    assert audio is None
    assert history == [{"role": "user", "content": "my answer"}]


def test_put_audio_in_chatbot_ignores_empty_input(monkeypatch):
    monkeypatch.setattr(chat_module, "transcribe", lambda path: "   ")
    assert chat_module.put_audio_in_chatbot(None, []) == (None, [])
    assert chat_module.put_audio_in_chatbot("clip.wav", []) == (None, [])


def test_chat_streams_reply(fake_client, tts_calls):
    history = [{"role": "user", "content": "I'm ready", "metadata": None}]
    partials = []
    for updated_history, audio in chat_module.chat_text(history, "gemini-3.1-flash-lite", ""):
        partials.append(updated_history[-1]["content"])
    final_history = updated_history

    assert partials[:3] == ["Good ", "Good answer. ", "Good answer. Next question?"]
    assert final_history[-1] == {"role": "assistant", "content": "Good answer. Next question?"}
    assert audio is None
    assert tts_calls == []


def test_chat_sends_clean_messages_with_system_prompt(fake_client, tts_calls):
    history = [{"role": "user", "content": "I'm ready", "metadata": None, "options": None}]
    list(chat_module.chat_text(history, "gemini-3.1-flash-lite", ""))

    messages = fake_client.calls[0]["messages"]
    assert messages[0] == {"role": "system", "content": SYSTEM_MESSAGE}
    assert messages[1] == {"role": "user", "content": "I'm ready"}


def test_chat_uses_position_description(fake_client, tts_calls):
    history = [{"role": "user", "content": "I'm ready"}]
    list(chat_module.chat_text(history, "gemini-3.1-flash-lite", "Data Engineer, Spark"))
    assert "Data Engineer, Spark" in fake_client.calls[0]["messages"][0]["content"]


@pytest.mark.parametrize(
    "model_name, expects_reasoning",
    [("gpt-6-luna", True), ("gemini-3.1-flash-lite", False), ("llama-3.3-70b-versatile", False)],
)
def test_reasoning_effort_only_for_gpt(fake_client, tts_calls, model_name, expects_reasoning):
    list(chat_module.chat_text([{"role": "user", "content": "Hi"}], model_name, ""))
    assert ("reasoning_effort" in fake_client.calls[0]) is expects_reasoning


def test_chat_audio_speaks_full_reply(fake_client, tts_calls):
    updates = list(chat_module.chat_audio([{"role": "user", "content": "Hi"}], "gpt-6-luna", ""))
    assert tts_calls == ["Good answer. Next question?"]
    assert updates[-1][1] == b"audio-bytes"
    assert all(audio is None for _, audio in updates[:-1])


def test_chat_does_nothing_without_pending_user_message(fake_client, tts_calls):
    history = [{"role": "assistant", "content": "Question 1?"}]
    assert list(chat_module.chat_text(history, "gpt-6-luna", "")) == [(history, None)]
    assert list(chat_module.chat_text([], "gpt-6-luna", "")) == [([], None)]
    assert fake_client.calls == []
