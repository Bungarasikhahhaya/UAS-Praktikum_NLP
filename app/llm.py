import os
import random
import re

import pandas as pd
from rapidfuzz import fuzz

from dotenv import load_dotenv
from google import genai

from app.prompts import SYSTEM_PROMPT

# =========================
# LOAD ENV
# =========================
load_dotenv()

# =========================
# PRIMARY MODEL (REALTIME)
# =========================
PRIMARY_MODEL = "gemini-2.5-flash"

# =========================
# FALLBACK GEMMA MODELS
# =========================
GEMMA_MODELS = [
    "models/gemma-4-26b-a4b-it",
]

# =========================
# API KEYS
# =========================
API_KEYS = [
    os.getenv("GEMINI_API_KEY_1"),
    os.getenv("GEMINI_API_KEY_0"),
]

# remove empty keys
API_KEYS = [k for k in API_KEYS if k]

if not API_KEYS:
    raise ValueError("Tidak ada Gemini API Key di .env")


# =========================
# CLEAN TEXT (TTS SAFE)
# =========================
def clean_text(text: str):

    text = re.sub(r"\*\*", "", text)
    text = re.sub(r"\*", "", text)
    text = re.sub(r"#", "", text)

    # remove markdown bullets
    text = re.sub(r"^\s*[-•]\s+", "", text, flags=re.MULTILINE)

    # remove numbering
    text = re.sub(r"^\s*\d+\.\s*", "", text, flags=re.MULTILINE)

    # normalize spaces
    text = re.sub(r"\n+", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# =========================
# VALIDATE RESPONSE
# =========================
def is_valid_response(resp):

    return (
        resp
        and hasattr(resp, "text")
        and resp.text
        and resp.text.strip()
    )


# =========================
# CREATE PROMPT
# =========================
def build_prompt(user_text):

    return f"""
{SYSTEM_PROMPT}

RULES:
- Jawaban harus 2 sampai 5 kalimat
- Jangan terlalu panjang
- Jangan menggunakan bullet point
- Jangan menggunakan markdown
- Cocok untuk voice assistant dan TTS
- Gunakan bahasa yang sama dengan user
- Support Bahasa Indonesia, English, dan Arabic
- Jawab natural seperti percakapan manusia
- Jangan halusinasi

USER:
{user_text}
""".strip()


# =========================
# CALL MODEL
# =========================
def call_model(model_name, prompt):

    keys = API_KEYS.copy()
    random.shuffle(keys)

    for key in keys:

        try:

            print(f"[LLM] Trying key: {key[:10]}... | Model: {model_name}")

            client = genai.Client(api_key=key)

            response = client.models.generate_content(
                model=model_name,
                contents=prompt
            )

            if is_valid_response(response):

                cleaned = clean_text(response.text)

                if cleaned:
                    return cleaned

        except Exception as e:

            print(f"[MODEL ERROR] {model_name}: {e}")

            continue

    return None


# =========================
# CSV FALLBACK
# gunakan hasil pipeline sebelumnya
# =========================
def csv_fallback(user_text):

    csv_path = "hasil_analisis_pipeline.csv"
    csv_path = "logs.csv"

    if not os.path.exists(csv_path):

        print("CSV fallback file tidak ditemukan")

        return None

    try:

        df = pd.read_csv(csv_path)

        best_score = 0
        best_response = None

        for _, row in df.iterrows():

            stt = str(row.get("stt", ""))
            llm = str(row.get("llm", ""))

            if not stt.strip():
                continue

            if not llm.strip():
                continue

            score = fuzz.partial_ratio(
                user_text.lower(),
                stt.lower()
            )

            if score > best_score:

                best_score = score
                best_response = llm

        print(f"[CSV FALLBACK SCORE]: {best_score}")

        # threshold similarity
        if best_score >= 70:

            return clean_text(best_response)

    except Exception as e:

        print("CSV FALLBACK ERROR:", e)

    return None


# =========================
# MAIN FUNCTION
# =========================
def generate_response(user_text):

    # =========================
    # VALIDATION
    # =========================
    if not user_text or not user_text.strip():

        return (
            "Maaf, saya tidak dapat memahami audio dengan jelas."
        )

    # =========================
    # BUILD PROMPT
    # =========================
    prompt = build_prompt(user_text)

    # =========================
    # 1. PRIMARY MODEL
    # Gemini Flash
    # =========================
    result = call_model(
        PRIMARY_MODEL,
        prompt
    )

    if result:

        print(f"Used model: {PRIMARY_MODEL}")

        return result

    # =========================
    # 2. GEMMA FALLBACK
    # =========================
    for model in GEMMA_MODELS:

        result = call_model(
            model,
            prompt
        )

        if result:

            print(f"Used fallback model: {model}")

            return result

    # =========================
    # 3. CSV FALLBACK
    # =========================
    result = csv_fallback(user_text)

    if result:

        print("Using CSV fallback")

        return result

    # =========================
    # 4. FINAL FALLBACK
    # =========================
    return (
        "Maaf, sistem AI sedang sibuk saat ini. "
        "Silakan coba beberapa saat lagi."
    )