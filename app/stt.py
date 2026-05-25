import whisper
import re

model = whisper.load_model("small")


def clean_text(text: str) -> str:
    text = re.sub(r"<\|.*?\|>", "", text)  # hapus token aneh
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def transcribe_audio(audio_path):

    try:
        result = model.transcribe(
            audio_path,

            task="transcribe",

         
            language=None,  

            fp16=False,
            beam_size=3,
            best_of=3,
            temperature=0,
            condition_on_previous_text=False,

            initial_prompt="""
            Audio hanya berisi:
            - Bahasa Indonesia
            - Bahasa Inggris
            - Bahasa Arab

            Jika ada bahasa lain, abaikan.
            Jika Arab, gunakan tulisan Arab.
            """
        )

        text = clean_text(result.get("text", ""))

        lang = result.get("language", "unknown")

        # =========================
        # LANGUAGE FILTER 3 BAHASA
        # =========================
        allowed = ["id", "en", "ar"]

        if lang not in allowed:
            lang = "mixed"

        return {
            "text": text,
            "language": lang,
            "segments": result.get("segments", [])
        }

    except Exception as e:
        print("STT ERROR:", e)
        return {
            "text": "",
            "language": "unknown",
            "segments": []
        }