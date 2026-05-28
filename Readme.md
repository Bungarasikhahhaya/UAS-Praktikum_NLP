# Code-Switching Multilingual Speech Assistant System

Sistem ini merupakan aplikasi **Multilingual Speech Assistant** berbasis Natural Language Processing (NLP) yang mampu memproses percakapan campuran Bahasa Indonesia, Inggris, dan Arab (*code-switching speech*). Sistem mendukung pipeline lengkap mulai dari input audio, transkripsi suara, generasi respons AI, hingga output audio otomatis.

---

# Fitur Utama

* Speech-to-Text menggunakan Whisper
* Multilingual support:

  * Bahasa Indonesia
  * English
  * Arabic
* Code-switching speech recognition
* AI response generation menggunakan Gemini & Gemma
* Text-to-Speech otomatis menggunakan gTTS
* REST API berbasis FastAPI
* Interface realtime menggunakan Gradio
* Logging otomatis ke CSV & JSON
* Analisis pipeline otomatis untuk dataset besar
* Validasi audio WAV asli
* Fallback system ketika model AI gagal

---

# Arsitektur Sistem

```text
Audio WAV
   ↓
Whisper STT
   ↓
Language Detection
   ↓
Gemini / Gemma LLM
   ↓
gTTS
   ↓
Audio Response
```

---

# Teknologi yang Digunakan

| Komponen             | Teknologi      |
| -------------------- | -------------- |
| Backend API          | FastAPI        |
| Frontend UI          | Gradio         |
| Speech-to-Text       | OpenAI Whisper |
| Large Language Model | Gemini & Gemma |
| Text-to-Speech       | gTTS           |
| Logging              | CSV & JSON     |
| Bahasa Pemrograman   | Python         |

---

# Struktur Folder

```text
voice-cs-system/
│
├── app/
│   ├── main.py
│   ├── stt.py
│   ├── llm.py
│   ├── tts.py
│   ├── prompts.py
│   └── utils.py
│
├── gradio_app/
│   └── app.py
│
├── data/
│   ├── corpus/
│   │   └── audio/
│   └── logs.csv
│
├── static/
│   └── audio/
│
├── temp/
│
├── hasil_analisis_pipeline.csv
├── progress.txt
├── requirements.txt
└── README.md
```

---

# Instalasi

## 1. Clone Repository

```bash
git clone https://github.com/username/voice-cs-system.git
cd voice-cs-system
```

---

## 2. Buat Virtual Environment

### Windows

```bash
python -m venv env
env\Scripts\activate
```

### Linux / Mac

```bash
python3 -m venv env
source env/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Konfigurasi API Key

Buat file `.env`

```env
GEMINI_API_KEY_0=YOUR_API_KEY
```

---

# Menjalankan FastAPI

```bash
uvicorn app.main:app --reload
```

API berjalan pada:

```text
http://127.0.0.1:8000
```

---

# Menjalankan Gradio

```bash
python gradio_app/app.py
```

Gradio berjalan pada:

```text
http://127.0.0.1:7860
```

---

# Format Audio yang Didukung

Sistem hanya menerima:

```text
.wav
```

Format lain seperti:

* mp3
* mp4
* m4a
* aac

akan otomatis ditolak.

---

# Analisis Pipeline

Pipeline evaluation digunakan untuk menguji sistem menggunakan dataset audio dalam jumlah besar.

## Menjalankan Analisis

```bash
python run_eval.py
```

---

# Sistem Batch

Analisis dilakukan per batch:

```python
run_eval(batch_start=0)
run_eval(batch_start=50)
run_eval(batch_start=100)
```

Setiap batch memproses:

```text
50 file audio
```

---

# Output Analisis

Hasil evaluasi disimpan pada:

```text
hasil_analisis_pipeline.csv
```

Kolom hasil:

| Kolom    | Deskripsi         |
| -------- | ----------------- |
| file     | Nama audio        |
| stt      | Hasil transkripsi |
| llm      | Respons AI        |
| language | Bahasa terdeteksi |
| latency  | Waktu proses      |

---

# Model yang Digunakan

## Speech-to-Text

```text
Whisper Large
```

---

## Large Language Model

### Realtime Gradio

* Gemini 2.5 Flash (utama)
* Gemma 4 26B (fallback)

### Analisis Pipeline

* Gemma 4 26B only

---

## Text-to-Speech

```text
gTTS
```

Bahasa otomatis mengikuti respons AI:

* Indonesia → suara Indonesia
* English → suara English
* Arabic → suara Arabic

---

# Logging System

Sistem otomatis menyimpan:

* transcript
* language
* AI response
* audio output
* latency

ke dalam:

* CSV
* JSON

---

# Validasi Audio

Sistem menggunakan:

```text
ffprobe
```

untuk memastikan file benar-benar WAV asli, bukan hanya mengganti ekstensi file.

---

# Contoh Pipeline

## Input

```text
Aku mau booking flight ke Jeddah
```

## Output STT

```text
Aku mau booking flight ke Jeddah
```

## AI Response

```text
Baik, saya dapat membantu informasi penerbangan ke Jeddah.
```

## Audio Response

```text
static/audio/xxxx.mp3
```

---

# Kelebihan Sistem

* Mendukung multilingual speech
* Mendukung code-switching
* Pipeline lengkap end-to-end
* Realtime voice assistant
* Logging otomatis
* Stabil dengan fallback AI
* Support batch evaluation

---

# Keterbatasan Sistem

* Bahasa Arab masih kurang optimal
* Whisper Large membutuhkan resource besar
* Latency meningkat pada audio panjang
* gTTS membutuhkan koneksi internet

---

# Dataset

Dataset terdiri dari:

* ±350 file audio WAV
* Bahasa Indonesia
* English
* Arabic
* Code-switching multilingual speech

---

# Author

Nama: Bunga Rasikhah Haya
NPM: 2308107010010
