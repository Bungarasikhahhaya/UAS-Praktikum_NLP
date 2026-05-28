from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import shutil
import uuid
import os
import time
import re
import subprocess

from app.utils import (
    ensure_directories,
    save_log,
    save_csv_log
)

from app.stt import transcribe_audio
from app.llm import generate_response
from app.tts import text_to_speech

app = FastAPI(
    title="Code-Switching Speech System"
)

# =========================
# INIT FOLDERS
# =========================
ensure_directories()

# =========================
# STATIC FILES
# =========================
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

# =========================
# CORS
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================
# HOME
# =========================
@app.get("/")
def home():

    return {
        "message": "System Running"
    }


# =========================
# CLEAN AI RESPONSE
# =========================
def clean_text(text):

    if not text:
        return ""

    # hapus markdown bold
    text = re.sub(r"\*\*", "", text)

    # hapus bullet markdown
    text = re.sub(
        r"^\s*[\-\*]\s+",
        "",
        text,
        flags=re.MULTILINE
    )

    # hapus numbering markdown
    text = re.sub(
        r"^\s*\d+\.\s*",
        "",
        text,
        flags=re.MULTILINE
    )

    # rapikan newline
    text = re.sub(r"\n+", "\n", text)

    return text.strip()


# =========================
# FALLBACK LLM
# =========================
def fallback_response(text):

    if not text.strip():
        return "Maaf, saya tidak dapat memahami audio."

    return f"[FALLBACK MODE] {text}"


# =========================
# VALIDASI FORMAT AUDIO
# HANYA WAV ASLI
# =========================
def validate_audio_file(audio_path):

    try:

        command = [
            "ffprobe",
            "-v", "error",
            "-show_entries",
            "format=format_name",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            audio_path
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True
        )

        format_name = result.stdout.strip().lower()

        print("\n=========================")
        print("DETECTED FORMAT:", format_name)
        print("=========================\n")

        # hanya wav asli
        allowed_formats = [
            "wav",
            "wave"
        ]

        is_wav = any(
            fmt in format_name
            for fmt in allowed_formats
        )

        if not is_wav:

            return (
                False,
                "Format audio tidak didukung. "
                "Sistem hanya menerima file WAV asli."
            )

        return True, None

    except Exception as e:

        print("\n=========================")
        print("VALIDATION ERROR:", e)
        print("=========================\n")

        return (
            False,
            "Gagal memvalidasi format audio."
        )


# =========================
# VOICE CHAT
# =========================
@app.post("/voice-chat")
async def voice_chat(audio: UploadFile = File(...)):

    start_time = time.time()

    # =========================
    # VALIDASI EXTENSION
    # =========================
    original_filename = audio.filename.lower()

    if not original_filename.endswith(".wav"):

        return {
            "success": False,
            "error": (
                "File tidak didukung. "
                "Gunakan file audio .wav"
            )
        }

    # =========================
    # SAVE TEMP AUDIO
    # =========================
    temp_filename = f"{uuid.uuid4()}.wav"

    temp_audio_path = os.path.join(
        "temp",
        temp_filename
    )

    with open(temp_audio_path, "wb") as buffer:

        shutil.copyfileobj(
            audio.file,
            buffer
        )

    print("\n=========================")
    print("AUDIO SAVED:", temp_audio_path)
    print("=========================\n")

    # =========================
    # VALIDASI FORMAT ASLI
    # =========================
    is_valid, error_message = validate_audio_file(
        temp_audio_path
    )

    if not is_valid:

        try:

            if os.path.exists(temp_audio_path):
                os.remove(temp_audio_path)

        except:
            pass

        return {
            "success": False,
            "error": error_message
        }

    # =========================
    # STT
    # =========================
    transcript = ""
    language = "unknown"
    segments = []

    try:

        stt_result = transcribe_audio(
            temp_audio_path
        )

        transcript = stt_result.get(
            "text",
            ""
        ).strip()

        language = stt_result.get(
            "language",
            "unknown"
        )

        segments = stt_result.get(
            "segments",
            []
        )

        print("\n=========================")
        print("TRANSCRIPT:", transcript)
        print("LANGUAGE:", language)
        print("=========================\n")

    except Exception as e:

        print("\n=========================")
        print("STT ERROR:", e)
        print("=========================\n")

    # =========================
    # LLM
    # =========================
    try:

        response_text = generate_response(
            transcript
        )

        response_text = clean_text(
            response_text
        )

        print("\n=========================")
        print("AI RESPONSE:", response_text)
        print("=========================\n")

    except Exception as e:

        print("\n=========================")
        print("LLM ERROR:", e)
        print("=========================\n")

        response_text = fallback_response(
            transcript
        )

    # =========================
    # TTS
    # =========================
    try:

        output_audio_path = text_to_speech(
            response_text
        )

        print("\n=========================")
        print("TTS SUCCESS")
        print("SAVED:", output_audio_path)
        print("=========================\n")

    except Exception as e:

        print("\n=========================")
        print("TTS ERROR:", e)
        print("=========================\n")

        output_audio_path = None

    # =========================
    # LATENCY
    # =========================
    latency = round(
        time.time() - start_time,
        2
    )

    # =========================
    # LOG DATA
    # =========================
    log_data = {

        "filename": audio.filename,

        "transcript": transcript,

        "language": language,

        "segments": str(segments),

        "response_text": response_text,

        "audio_response": output_audio_path,

        "latency_seconds": latency
    }

    # =========================
    # SAVE LOGS
    # =========================
    try:

        save_log(log_data)

        save_csv_log(log_data)

    except Exception as e:

        print("\n=========================")
        print("LOG ERROR:", e)
        print("=========================\n")

    # =========================
    # CLEAN TEMP FILE
    # =========================
    try:

        if os.path.exists(temp_audio_path):

            os.remove(temp_audio_path)

            print("TEMP FILE DELETED")

    except Exception as e:

        print("\n=========================")
        print("CLEANUP ERROR:", e)
        print("=========================\n")

    # =========================
    # RESPONSE
    # =========================
    return {

        "success": True,

        "transcript": transcript,

        "language": language,

        "response_text": response_text,

        "audio_response": output_audio_path,

        "latency_seconds": latency
    }