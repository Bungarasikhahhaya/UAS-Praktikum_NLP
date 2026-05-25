import gradio as gr
import requests

API_URL = "http://127.0.0.1:8000/voice-chat"


def process_audio(audio_path):

    if audio_path is None:
        return (
            "No audio provided",
            "",
            None
        )

    try:

        with open(audio_path, "rb") as f:

            files = {
                "audio": (
                    "audio.wav",
                    f,
                    "audio/wav"
                )
            }

            response = requests.post(
                API_URL,
                files=files,
                timeout=300
            )

    except Exception as e:

        return (
            f"Request Error: {str(e)}",
            "",
            None
        )

    # =========================
    # ERROR
    # =========================
    if response.status_code != 200:

        return (
            f"Server Error: {response.status_code}",
            response.text,
            None
        )

    # =========================
    # JSON
    # =========================
    try:

        result = response.json()

    except Exception:

        return (
            "Response bukan JSON",
            response.text,
            None
        )

    # =========================
    # GET RESULT
    # =========================
    transcript = result.get(
        "transcript",
        ""
    )

    ai_response = result.get(
        "response_text",
        ""
    )

    audio_response = result.get(
        "audio_response",
        None
    )

    return (
        transcript,
        ai_response,
        audio_response
    )


# =========================
# GUI
# =========================
iface = gr.Interface(

    fn=process_audio,

    inputs=gr.Audio(
        type="filepath",
        label="Upload / Record Audio"
    ),

    outputs=[

        gr.Textbox(
            label="Transcript"
        ),

        gr.Textbox(
            label="AI Response"
        ),

        gr.Audio(
            label="AI Voice Response",
            type="filepath"
        )

    ],

    title="Multilingual Code-Switching Speech System",

    description="""
Speech → Whisper STT → Gemini → Coqui TTS
"""
)

if __name__ == "__main__":

    iface.launch(
        server_name="127.0.0.1",
        server_port=7860
    )