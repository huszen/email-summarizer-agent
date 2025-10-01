import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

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
SUMMARY_SUBJECT = "📬 Ringkasan Email Terbaru"
DEFAULT_RECEIVER = os.getenv("SUMMARY_RECEIVER", "hasbihd@research.com")
LANGUAGE_MODE = "en" # "id" = Bahasa Indonesia, "en"= English
