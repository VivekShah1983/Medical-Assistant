# apps/gradio_app.py

import gradio as gr
from src.agents import Care_Orchastrator_Agent

# -------------------------------
# Agent placeholder
# -------------------------------
agent = None

# -------------------------------
# Utility functions
# -------------------------------
def clear_query():
    agent.clear_chat()
    return ""

def clear_output():
    agent.clear_chat()
    return []

def transcribe(audio_path):
    """
    Dummy transcription function.
    Replace with your actual audio-to-text logic.
    """
    if not audio_path:
        return ""
    # For example: call your ASR model here
    return "Transcribed text from audio"

# -------------------------------
# Chat flow
# -------------------------------
def chat_flow(user_msg, chat_history):
    if not user_msg.strip():
        return chat_history, ""

    chat_history = chat_history or []

    # Add user message
    chat_history.append({
        "role": "user",
        "content": user_msg
    })

    # Call your agent
    ai_response = agent.invoke(user_msg)

    # Add assistant response
    chat_history.append({
        "role": "assistant",
        "content": ai_response
    })

    return chat_history, ""

# -------------------------------
# UI
# -------------------------------
with gr.Blocks() as demo:

    gr.Markdown("""
    <div style="text-align:center;">
        <h1>🩺 AI Medical Assistant Chat</h1>
        <p style="font-size:18px; color: #555;">
            Multi-turn medical consultation assistant.<br>
            Ask follow-up questions!
        </p>
    </div>
    """)

    with gr.Row():

        # ---------------------------
        # LEFT — Chat
        # ---------------------------
        with gr.Column(scale=2):

            chatbox = gr.Chatbot(
                label="Medical Diagnosis Assistant",
                height=450,
                allow_tags=False,
                render_markdown=True
            )

            clear_output_btn = gr.Button("🧹 Clear Chat")

        # ---------------------------
        # RIGHT — Input + Voice
        # ---------------------------
        with gr.Column(scale=1):

            user_query_box = gr.Textbox(
                label="Your Message",
                placeholder="Provide your symptoms...",
                lines=2
            )

            audio_input = gr.Audio(
                type="filepath",
                label="🎤 Record your voice (Click → Record → Stop)"
            )

            # When recording stops → fill textbox
            audio_input.change(
                fn=transcribe,
                inputs=audio_input,
                outputs=user_query_box
            )

            with gr.Row():
                submit_btn = gr.Button("💬 Send", variant="primary")
                clear_query_btn = gr.Button("🧹 Clear Input")

                # -------------------------------
                # Events
                # -------------------------------
                submit_btn.click(
                    chat_flow,
                    inputs=[user_query_box, chatbox],
                    outputs=[chatbox, user_query_box]
                )

                clear_query_btn.click(clear_query, outputs=[user_query_box])

                clear_output_btn.click(
                    clear_output,
                    outputs=[chatbox]
                )

# -------------------------------
# Launch
# -------------------------------
def main():
    global agent, demo
    agent = Care_Orchastrator_Agent()
    demo.launch(
        debug=True,
        inbrowser=True,
        theme=gr.themes.Soft(primary_hue="blue", secondary_hue="purple")
    )

if __name__ == "__main__":
    print("Agent is created and ready to orchestrate tasks.")
    main()