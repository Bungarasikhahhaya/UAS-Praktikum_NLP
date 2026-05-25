from gtts import gTTS
from langdetect import detect
import uuid
import os

# =========================
# TEXT TO SPEECH
# =========================
def text_to_speech(text):

    try:

        # =========================
        # DETECT LANGUAGE
        # =========================
        detected_lang = detect(text)

    except:
        detected_lang = "id"

    # =========================
    # SUPPORTED LANGUAGES
    # =========================
    if detected_lang not in ["id", "en", "ar"]:
        detected_lang = "id"

    print("\n=========================")
    print("TTS LANGUAGE:", detected_lang)
    print("=========================\n")

    # =========================
    # OUTPUT DIRECTORY
    # =========================
    output_dir = "static/audio"

    os.makedirs(output_dir, exist_ok=True)

    # =========================
    # OUTPUT FILE
    # =========================
    filename = f"{uuid.uuid4()}.mp3"

    output_path = os.path.join(
        output_dir,
        filename
    )

    # =========================
    # GENERATE TTS
    # =========================
    tts = gTTS(
        text=text,
        lang=detected_lang,
        slow=False
    )

    tts.save(output_path)

    print("TTS SAVED:", output_path)

    return output_path