import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

# Suppose you want to summarize "yesterday"
yesterday = datetime.now() - timedelta(days=1)
summary_date = yesterday.strftime("%d %B %Y")  # e.g., "30 September 2025"

# Load .env
load_dotenv()

EMAIL_METHOD = "GMAIL" # "IMAP" <- if you want to use IMAP , # "GMAIL" <- if you are using GCP

# Base directory (project root)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Gmail
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']
CREDENTIAL_PATH = os.path.join(BASE_DIR, "credentials.json")
TOKEN_PATH = os.path.join(BASE_DIR, "token.json")

# LLM
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-2.5-flash-lite"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"

# Email summary
SUMMARY_SUBJECT = f"📬 Email Summary : {summary_date}"
DEFAULT_RECEIVER = os.getenv("SUMMARY_RECEIVER")
LANGUAGE_MODE = "id" # "id" = Bahasa Indonesia, "en"= English

# IMAP & SMTP
IMAP_SERVER = os.getenv("IMAP_SERVER")
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
