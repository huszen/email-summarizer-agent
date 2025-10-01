from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from email.mime.text import MIMEText
import base64
import email
import os
import requests
import json
from bs4 import BeautifulSoup
import re
from datetime import datetime, timedelta

# Gmail API scope (read & send)
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

def gmail_service():
    creds = None

    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            # refresh token automatically
            creds.refresh(Request())
        else:

            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json",SCOPES
            )
            creds = flow.run_local_server(port=0)
        
        with open("token.json", "w") as token:
            token.write(creds.to_json())
        
    return build("gmail", "v1", credentials=creds)
    

def get_emails_subject(service):
    results = service.users().messages().list(userId='me', maxResults=5).execute()
    messages = results.get('messages',[])
    for msg in messages:
        txt = service.users().messages().get(userId='me', id=msg['id']).execute()
        payload=txt['payload']
        headers=payload['headers']
        subject=[i['value'] for i in headers if i['name'] == 'Subject']
        print('Subject',subject)

# service = gmail_service()
# get_emails(service)

def get_email_body(msg):
    payload = msg['payload']
    body=""

    def decode_data(data):
        return base64.urlsafe_b64decode(data).decode('utf-8')

    if 'parts' in payload:
        for part in payload['parts']:
            mime_type = part['mimeType']
            data = part['body'].get('data')
            if not data:
                continue

            if mime_type == 'text/plain':
                body = decode_data(data)
                break
            elif mime_type == 'text/html' and not body:
                # fallback: parse HTML
                html = decode_data(data)
                body = BeautifulSoup(html, "html.parser").get_text()
    else:
        data = payload['body'].get('data')
        if data:
            body = decode_data(data)
    
    return body

def clean_email_body(raw_body, max_words=200):
    # 1. If HTML → parse
    if "<html" in raw_body.lower() or "<body" in raw_body.lower():
        soup = BeautifulSoup(raw_body, "html.parser")

        # Remove unwanted tags completely
        for tag in soup(["script", "style", "head", "title", "meta", "link"]):
            tag.extract()

        # Get text
        text = soup.get_text(separator=" ")
    else:
        text = raw_body

    # 2. Remove URLs (tracking links)
    text = re.sub(r"http\S+", "", text)

    # 3. Remove common boilerplate
    boilerplate_keywords = [
        "unsubscribe", "view in browser", "privacy policy",
        "copyright", "all rights reserved", "help center"
    ]
    lines = []
    for line in text.splitlines():
        low = line.lower().strip()
        if not low:
            continue
        if any(keyword in low for keyword in boilerplate_keywords):
            continue
        lines.append(line.strip())

    text = " ".join(lines)

    text = re.sub(r"[-_]{5,}", " ", text)
    # 4. Normalize whitespace
    text = re.sub(r"\s+", " ", text).strip()

    # 5. Truncate
    words = text.split()
    if len(words) > max_words:
        text = " ".join(words[:max_words]) + "..."

    return text

def preprocess_emails(emails, max_words=200):
    """Take list of raw emails and clean them"""
    cleaned = []
    for email in emails:
        subject = email.get("subject", "").strip()
        body = email.get("body", "")

        cleaned_body = clean_email_body(body, max_words=max_words)
        cleaned.append({
            "subject": subject,
            "body": cleaned_body
        })
    return cleaned


def get_latest_emails(service, max_results=5, max_words=200):
    """Fetch latest emails and clean them"""
    print("Taking emails, please wait ...")
    result = service.users().messages().list(userId='me', maxResults=max_results).execute()
    messages = result.get('messages', [])

    raw_emails = []

    for msg in messages:
        txt = service.users().messages().get(userId='me', id=msg['id']).execute()

        # subject
        headers = txt['payload']['headers']
        subject = next((i['value'] for i in headers if i['name'] == 'Subject'), "(No Subject)")

        # raw body
        body_text = get_email_body(txt)

        raw_emails.append({
            "subject": subject,
            "body": body_text
        })

    print("Emails taken 😎")

    # preprocess after collecting
    return preprocess_emails(raw_emails, max_words=max_words)

def get_yesterday_emails(service, max_words = 200):
    yesterday = datetime.now() - timedelta(days=1)
    today = datetime.now()

    # gmail query for emails between yesterday and today
    query = f"after:{yesterday.strftime('%Y/%m/%d')} before:{today.strftime('%Y/%m/%d')}"

    print(f"📩 Fetching emails with query: {query}")

    result = service.users().messages().list(
        userId="me",
        q=query
    ).execute()

    messages = result.get("messages", [])

    if not messages:
        print("⚠️ No emails from yesterday.")
        return []
    
    raw_emails = []

    for msg in messages:
        txt = service.users().messages().get(userId='me', id=msg['id']).execute()

        # subject
        headers = txt['payload']['headers']
        subject = next((i['value'] for i in headers if i['name'] == "Subject"), "(No Subject)")

        # raw body
        body_text = get_email_body(txt)

        raw_emails.append({
            "subject":subject,
            "body":body_text
        })

    print(f"✅ Found {len(raw_emails)} emails from yesterday.")
    return preprocess_emails(raw_emails, max_words=max_words)
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-2.5-flash-lite" 
url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"

def summarize(text):
    body = {
    "contents": [{
        "parts": [{
            "text": (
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
        }]
    }]
}

    headers = {
        "Content-Type": "application/json"
    }
    
    req = requests.post(url, headers=headers, json=body)
    data = req.json()

    # Debug: print whole response if something goes wrong
    if "candidates" not in data:
        print("⚠️ API error:", json.dumps(data, indent=2))
        return None

    return data['candidates'][0]['content']['parts'][0]['text']

def markdown_to_html(md_text):
    md_text = re.sub(r"^🔎 (.*)$", r"<h2>🔎 \1</h2>", md_text, flags=re.MULTILINE)
    md_text = re.sub(r"^\*\*(.+?)\*\*$", r"<h3>\1</h3>", md_text, flags=re.MULTILINE)

    # Convert bold
    md_text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", md_text)

    # convert bullet points
    lines = []
    in_list = False
    for line in md_text.splitlines():
        if line.strip().startswith("* "):
            if not in_list:
                lines.append("<ul>")
                in_list = True
            lines.append(f"<li>{line.strip()[2:]}</li>")
        else:
            if in_list:
                lines.append("</ul>")
                in_list = False
            if line.strip():
                lines.append(f"<p>{line.strip()}</p>")  # wrap normal text in <p>
    
    if in_list:
        lines.append("</ul>")

    return "\n".join(lines)

def wrap_html(content: str) -> str:
    return f"""
    <html>
    <head>
      <style>
        body {{
          font-family: Arial, sans-serif;
          line-height: 1.6;
          background: #f9f9f9;
          color: #333;
        }}
        h2 {{
          color: #2c3e50;
        }}
        h3 {{
          margin-top: 15px;
          color: #34495e;
        }}
        ul {{
          margin: 5px 0 15px 20px;
        }}
        li {{
          margin-bottom: 6px;
        }}
      </style>
    </head>
    <body>
        <div style="max-width:600px;margin:20px auto;padding:20px;background:#fff;border-radius:8px;box-shadow:0 2px 6px rgba(0,0,0,0.1);">
            {content}
        </div>
    </body>
    </html>
    """


def send_email(service, to, subject, html_content):
    message = MIMEText(html_content, "html")

    message["To"] = to
    message["From"] = 'me'
    message["Subject"] = subject

    encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")

    send_body = {"raw":encoded_message}
    sent = service.users().messages().send(userId="me", body=send_body).execute()

    print(f"✅ Email sent to {to}, Message ID: {sent['id']}")
    return sent

if __name__ == "__main__":
    service = gmail_service()
    # emails = get_latest_emails(service, max_results=5)
    emails = get_yesterday_emails(service=service)

    if not emails:
        print("No Emails Found")
    else:
        print("📩 Input emails to Gemini (truncated to 200 words each):")
        print(json.dumps(emails, indent=2, ensure_ascii=False))

        # ubah ke string terstruktur untuk dikirim ke Gemini
        structured_text = "\n\n".join(
            [f"Subject: {email['subject']}\nBody: {email['body']}" for email in emails]
        )

        summary_md = summarize(structured_text)
        print("\n🔎 Summary yesterday emails:")
        print(summary_md)

        summary_html = markdown_to_html(summary_md)
        summary_html = wrap_html(summary_html)

        # sent summary
        send_email(
            service,
            to="hasbihd.research@gmail.com",
            subject="📬 Ringkasan Email Terbaru",
            html_content=summary_html
        )