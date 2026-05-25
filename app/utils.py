import os
import json
import csv
from datetime import datetime


# =========================
# CREATE DIRECTORIES
# =========================
def ensure_directories():

    folders = [
        "temp",
        "outputs",
        "logs",
        "data/corpus/audio",
        "data/corpus/transcripts",
        "data"
    ]

    for folder in folders:
        os.makedirs(folder, exist_ok=True)


# =========================
# JSON LOGGER (existing system)
# =========================
def save_log(data, filename="pipeline_log.json"):

    path = os.path.join("logs", filename)

    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            try:
                logs = json.load(f)
            except:
                logs = []
    else:
        logs = []

    data["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    logs.append(data)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(logs, f, indent=4, ensure_ascii=False)


# =========================
# CSV LOGGER (NEW - IMPORTANT FOR NLP DATASET)
# =========================
def save_csv_log(data, filename="logs.csv"):

    path = os.path.join("data", filename)

    file_exists = os.path.isfile(path)

    # flatten segments kalau ada
    row = data.copy()

    if isinstance(row.get("segments"), list):
        row["segments"] = json.dumps(row["segments"], ensure_ascii=False)

    if isinstance(row.get("timestamp"), datetime):
        row["timestamp"] = row["timestamp"].strftime("%Y-%m-%d %H:%M:%S")

    # tambah timestamp kalau belum ada
    if "timestamp" not in row:
        row["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())

        if not file_exists:
            writer.writeheader()

        writer.writerow(row)