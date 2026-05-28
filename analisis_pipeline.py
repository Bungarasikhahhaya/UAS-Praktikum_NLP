import requests
import os
import time
import csv

API_URL = "http://127.0.0.1:8000/voice-chat"
AUDIO_DIR = "data/corpus/audio"

PROGRESS_FILE = "progress.txt"
RESULT_FILE = "hasil_analisis_pipeline.csv"

BATCH_SIZE = 50
MAX_RETRY = 3


# =========================
# PROGRESS SYSTEM
# =========================
def get_progress():
    if not os.path.exists(PROGRESS_FILE):
        return set()

    with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
        return set(line.strip() for line in f.readlines())


def add_progress(filename):
    with open(PROGRESS_FILE, "a", encoding="utf-8") as f:
        f.write(filename + "\n")


# =========================
# SAVE CSV
# =========================
def append_result(row):
    file_exists = os.path.isfile(RESULT_FILE)

    with open(RESULT_FILE, "a", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(
            csvfile,
            fieldnames=[
                "file",
                "stt",
                "llm",
                "language",
                "latency"
            ],
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow(row)


# =========================
# REQUEST WITH RETRY
# =========================
def send_request(path):
    for attempt in range(MAX_RETRY):
        try:
            with open(path, "rb") as audio:
                files_payload = {"audio": audio}
                data_payload = {"mode": "preserve"}

                r = requests.post(
                    API_URL,
                    files=files_payload,
                    data=data_payload,
                    timeout=900
                )

            if r.status_code == 200:
                return r

        except Exception as e:
            print(f"[RETRY {attempt+1}] Error: {e}")
            time.sleep(2)

    return None


# =========================
# MAIN PIPELINE
# =========================
def run_eval(batch_start=0):

    all_files = sorted([
        f for f in os.listdir(AUDIO_DIR)
        if f.endswith(".wav")
    ])

    batch_end = batch_start + BATCH_SIZE
    files = all_files[batch_start:batch_end]

    done_files = get_progress()

    print("\n=========================")
    print(f"TOTAL FILES      : {len(all_files)}")
    print(f"BATCH START      : {batch_start}")
    print(f"BATCH END        : {batch_end}")
    print(f"FILES IN BATCH   : {len(files)}")
    print(f"ALREADY DONE     : {len(done_files)}")
    print("=========================\n")

    for f in files:

        if f in done_files:
            print(f"SKIP: {f}")
            continue

        path = os.path.join(AUDIO_DIR, f)
        start = time.time()

        r = send_request(path)

        latency = round(time.time() - start, 3)

        if r is None:
            print(f"✗ FAILED (ALL RETRIES): {f}")
            continue

        try:
            data = r.json()

            stt_text = data.get("transcript", "")
            llm_text = data.get("response_text", "")
            language = data.get("language", "unknown")

            row = {
                "file": f,
                "stt": stt_text,
                "llm": llm_text,
                "language": language,
                "latency": latency
            }

            append_result(row)
            add_progress(f)

            print(f"✓ SUCCESS: {f}")

        except Exception as e:
            print(f"✗ ERROR PARSING: {f} | {e}")

    print("\nDONE BATCH")


# =========================
# RUN BATCH (50 - 50 MANUAL)
# =========================
if __name__ == "__main__":

    # 🔥 GANTI INI SETIAP RUN

    # run_eval(batch_start=0)     # batch 1 (0–49)
    # run_eval(batch_start=50)  # batch 2 (50–99)
    # run_eval(batch_start=100) # batch 3 (100–149)
    # run_eval(batch_start=150) # batch 4 (150–199)
    # run_eval(batch_start=200) # batch 5 (200–249)
    # run_eval(batch_start=250) # batch 5 (249–299)
    run_eval(batch_start=300)     # batch 7 (300–349)
    