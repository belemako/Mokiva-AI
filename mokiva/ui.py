import gradio as gr

from mokiva.chat import chat_audio, chat_text, put_audio_in_chatbot, put_message_in_chatbot
from mokiva.config import DEFAULT_MODEL, MODELS


def build_ui():
    with gr.Blocks(title="Mokiva AI") as ui:
        gr.Markdown("## Mokiva AI — Mock Interview Coach")

        with gr.Row():
            model = gr.Dropdown(
                choices=list(MODELS.keys()),
                value=DEFAULT_MODEL,
                label="Model",
            )

        with gr.Row():
            position_description = gr.Textbox(
                label="Position description (optional)",
                placeholder="Paste the job description here to get role-specific questions. Leave empty for a general interview.",
                lines=5,
            )

        with gr.Row():
            chatbot = gr.Chatbot(height=400, type="messages")

        with gr.Row():
            message = gr.Textbox(label="Type your answer", scale=3)
            audio_input = gr.Audio(
                sources=["microphone"],
                type="filepath",
                label="...or record your voice",
                scale=1,
            )

        with gr.Row():
            audio_output = gr.Audio(autoplay=True, label="Coach reply")

        with gr.Row():
            restart = gr.Button("Restart interview", variant="secondary")

        # Text path — stream text only
        text_event = message.submit(
            put_message_in_chatbot,
            inputs=[message, chatbot],
            outputs=[message, chatbot],
        ).then(
            chat_text,
            inputs=[chatbot, model, position_description],
            outputs=[chatbot, audio_output],
        )
        # Audio input path — stream text, then speak the full reply
        audio_event = audio_input.stop_recording(
            put_audio_in_chatbot,
            inputs=[audio_input, chatbot],
            outputs=[audio_input, chatbot],
        ).then(
            chat_audio,
            inputs=[chatbot, model, position_description],
            outputs=[chatbot, audio_output],
        )

        # Restart — clear the conversation but keep model + position description
        restart.click(
            lambda: ([], "", None, None),
            inputs=None,
            outputs=[chatbot, message, audio_input, audio_output],
            cancels=[text_event, audio_event],
        )

    return ui
