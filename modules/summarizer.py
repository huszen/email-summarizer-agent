import requests
import json
from config import URL, LANGUAGE_MODE

def build_prompt(text):
    if LANGUAGE_MODE == "id":
        return (
            "Kamu adalah asisten email. "
            "Tugasmu adalah membuat ringkasan email dalam Bahasa Indonesia. "
            "Ikuti aturan berikut:\n"
            "1. Gunakan **judul email (subject)** sebagai header.\n"
            "2. Ringkas isi email dalam 3–5 poin penting, bukan 1 kalimat.\n"
            "3. Sertakan detail penting seperti: nama perusahaan, posisi, gaji, tanggal, tindakan yang diminta.\n"
            "4. Jika ada tindakan yang diperlukan pengguna, tuliskan dengan jelas.\n"
            "5. Jangan tambahkan kata lain selain ringkasan.\n\n"
            f"Teks email:\n{text}"
        )
    elif LANGUAGE_MODE == "en":
        return (
            "You are an email assistant. "
            "Your task is to summarize emails in English. "
            "Follow these rules:\n"
            "1. Use the **email subject** as a header.\n"
            "2. Summarize the body into 3–5 bullet points, not just one sentence.\n"
            "3. Include key details like: company name, position, salary, date, and required actions.\n"
            "4. If any action is required from the user, state it clearly.\n"
            "5. Do not add extra words beyond the summary.\n\n"
            f"Email text:\n{text}"
        )
    else:
        raise ValueError(f"Unsupported LANGUAGE_MODE: {LANGUAGE_MODE}")


def summarize(text):
    body = {
    "contents": [{
        "parts": [{
            "text": build_prompt(text)
        }]
    }]
}

    headers = {
        "Content-Type": "application/json"
    }
    
    req = requests.post(URL, headers=headers, json=body)
    data = req.json()

    # Debug: print whole response if something goes wrong
    if "candidates" not in data:
        print("⚠️ API error:", json.dumps(data, indent=2))
        return None

    return data['candidates'][0]['content']['parts'][0]['text']