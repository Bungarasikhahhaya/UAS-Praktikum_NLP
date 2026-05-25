import re

# =========================================
# MULTILINGUAL DICTIONARY
# =========================================

ENGLISH_WORDS = [
    "hello",
    "please",
    "thanks",
    "thank",
    "help",
    "today",
    "food",
    "assignment",
    "project",
    "tired",
    "now",
    "can",
    "you",
    "with",
    "this",
    "good",
    "morning",
    "night",
    "afternoon",
    "yes",
    "no",
    "sorry",
    "welcome",
    "task",
    "meeting",
    "class",
    "study",
    "deadline",
    "submit"
]

ARABIC_WORDS = [
    "syukran",
    "akhi",
    "ukhti",
    "ana",
    "antum",
    "assalamualaikum",
    "waalaikumsalam",
    "afwan",
    "barakallah",
    "jazakallah",
    "insyaallah",
    "alhamdulillah",
    "subhanallah",
    "masyaallah"
]

INDONESIAN_WORDS = [
    "halo",
    "hai",
    "selamat",
    "pagi",
    "siang",
    "malam",
    "saya",
    "kamu",
    "dia",
    "mereka",
    "kita",
    "hari",
    "ini",
    "makan",
    "minum",
    "tugas",
    "kuliah",
    "kampus",
    "belajar",
    "kelas",
    "dosen",
    "teman",
    "bantu",
    "tolong",
    "terima",
    "kasih",
    "apa",
    "kabar",
    "baik",
    "capek"
]

# =========================================
# NORMALIZATION FUNCTION
# =========================================

def normalize_text(text):

    # lowercase
    text = text.lower()

    # remove punctuation
    text = re.sub(r"[^\w\s]", "", text)

    # slang normalization
    replacements = {
        "gk": "tidak",
        "ga": "tidak",
        "nggak": "tidak",
        "tdk": "tidak",
        "pls": "please",
        "plis": "please",
        "u": "you",
        "thx": "thanks",
        "makasih": "terima kasih",
        "mksh": "terima kasih",
        "sykran": "syukran"
    }

    words = text.split()

    normalized_words = []

    for word in words:

        if word in replacements:
            normalized_words.append(replacements[word])

        else:
            normalized_words.append(word)

    normalized_text = " ".join(normalized_words)

    return normalized_text

# =========================================
# LANGUAGE TAGGING FUNCTION
# =========================================

def language_tagging(text):

    words = text.split()

    tagged_words = []

    for word in words:

        clean_word = word.lower()

        # English
        if clean_word in ENGLISH_WORDS:
            lang = "EN"

        # Arabic
        elif clean_word in ARABIC_WORDS:
            lang = "AR"

        # Indonesian
        elif clean_word in INDONESIAN_WORDS:
            lang = "ID"

        # Unknown
        else:
            lang = "UNKNOWN"

        tagged_words.append({
            "word": word,
            "lang": lang
        })

    return tagged_words

# =========================================
# DETECT USED LANGUAGES
# =========================================

def get_detected_languages(tagged_words):

    languages = set()

    for item in tagged_words:

        languages.add(item["lang"])

    return list(languages)

# =========================================
# MAIN TEST
# =========================================

if __name__ == "__main__":

    sample_text = "Halo can u help me with this tugas syukran?"

    print("=== ORIGINAL TEXT ===")
    print(sample_text)

    normalized = normalize_text(sample_text)

    print("\n=== NORMALIZED TEXT ===")
    print(normalized)

    tagged = language_tagging(normalized)

    print("\n=== LANGUAGE TAGGING ===")

    for item in tagged:
        print(f"{item['word']} -> {item['lang']}")

    detected_languages = get_detected_languages(tagged)

    print("\n=== DETECTED LANGUAGES ===")
    print(detected_languages)