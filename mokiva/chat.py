from mokiva.audio import text_to_speech, transcribe
from mokiva.config import client_for_model
from mokiva.prompts import build_system_message


def put_message_in_chatbot(message, history):
    return "", history + [{"role": "user", "content": message}]


def put_audio_in_chatbot(audio_path, history):
    if not audio_path:
        return None, history
    text = transcribe(audio_path).strip()
    if text:
        history = history + [{"role": "user", "content": text}]
    return None, history


def chat(history, model_name, position_description="", speak=False):
    """Stream the coach reply into the chatbot; TTS only for mic input."""
    # Gradio adds extra keys (metadata, options) that the chat APIs reject
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    if not history or history[-1]["role"] != "user":
        yield history, None
        return

    system = build_system_message(position_description)
    messages = [{"role": "system", "content": system}] + history

    # Gemini/Groq do not support reasoning_effort
    kwargs = {"model": model_name, "messages": messages, "stream": True}
    if model_name.startswith("gpt-"):
        kwargs["reasoning_effort"] = "none"

    history = history + [{"role": "assistant", "content": ""}]
    reply = ""
    stream = client_for_model(model_name).chat.completions.create(**kwargs)
    for chunk in stream:
        if not chunk.choices:
            continue
        reply += chunk.choices[0].delta.content or ""
        history[-1]["content"] = reply
        yield history, None

    audio = text_to_speech(reply) if speak else None
    yield history, audio


def chat_text(history, model_name, position_description):
    yield from chat(history, model_name, position_description, speak=False)


def chat_audio(history, model_name, position_description):
    yield from chat(history, model_name, position_description, speak=True)
