# 📬 Email Summarizer

Email Summarizer is a Python project that connects to **Gmail API**, fetches your latest emails, summarizes them using **Google Gemini API**, and sends the summary back to your inbox in a neat HTML format.

---

## 🚀 Features

- Authenticate securely with Gmail using OAuth2 (`credentials.json`, `token.json`).
- Fetch yesterday’s emails automatically.
- Preprocess and clean email bodies.
- Summarize email content with **Google Gemini**.
- Format summaries into clean HTML (headings, bullet points).
- Send the summarized digest back to your email.

---

## 📂 Project Structure

```
email_summarizer/
│── config.py          # Global config and environment variables
│── .env               # API keys and secrets
│── .gitignore         # Ignore sensitive files
│── credentials.json   # Gmail API credentials
│── token.json         # OAuth2 access token
│── requirements.txt   # Python dependencies
│── scripts/
│   └── main.py        # Main entry point
│── helper/
│   └── gmail_service.py
│   └── fetcher.py
│   └── formatter.py
│   └── preprocessing.py
│   └── sender.py
│   └── summarizer.py
```

---

## 🔧 Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/huszen/email-summarizer.git
   cd email-summarizer
   ```

2. **Create a virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate   # Linux / macOS
   venv\Scripts\activate      # Windows
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**  
   Create a `.env` file in the project root:

   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   SUMMARY_RECEIVER=your_email@example.com
   ```

5. **Set up Gmail API credentials**
   - Download `credentials.json` from [Google Cloud Console](https://console.cloud.google.com/).
   - Place it in the project root.
   - The first time you run the script, it will generate `token.json`.

---

## ▶️ Usage

Run the summarizer:

```bash
python -m scripts.main
```

It will:

1. Fetch yesterday’s emails.
2. Summarize them via Gemini.
3. Send the summary email back to you.

---

## ✅ Example Output

Here’s how the summary email looks in your inbox:

- **🔎 Summary Section**
- Clear **headings**
- **Bullet points** for quick scanning
- Clean HTML formatting

---

## 📌 Notes

- Make sure IMAP is enabled in your Gmail settings.
- Keep `credentials.json` and `token.json` safe (don’t share them).
- This project is for **personal use**; avoid using it for mass email processing without respecting Gmail’s limits.

---

## 📜 License

MIT License. Free to use and modify.
