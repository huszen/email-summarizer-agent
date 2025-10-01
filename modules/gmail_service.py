import os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import base64
from bs4 import BeautifulSoup
from modules.preprocessing import preprocess_emails
from datetime import datetime, timedelta
from config import SCOPES, CREDENTIAL_PATH, TOKEN_PATH

# upgrade
import imaplib
import email
from email.header import decode_header

def fetch_emails(imap_server, email_user, email_pass, folder="INBOX", since=None):
    mail = imaplib.IMAP4_SSL(imap_server)
    mail.login(email_user, email_pass)
    mail.select(folder)

    # search emails since a certain date
    criteria = f'(SINCE "{since}")' if since else "ALL"
    status, messages = mail.search(None, criteria)

    emails = []
    for num in messages[0].split():
        status, msg_data = mail.fetch(num, '(RFC822)')
        msg = email.message_from_bytes(msg_data[0][1])
        subject, encoding = decode_header(msg["Subject"])[0]

        if isinstance(subject, bytes):
            subject = subject.decode(encoding or "utf-8")
        
        # get plain text body
        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body = part.get_payload(decode=True).decode()
                elif part.get_content_type() == "text.html" and not body:
                    html = part.get_payload(decode=True).decode()
                    body = BeautifulSoup(html, "html.parser").get_text()
        else:
            body = msg.get_payload(decode=True).decode()
        
        emails.append({
            "subject": subject,
            "body":body
        })
    
    mail.logout()
    return preprocess_emails(emails, max_words=200)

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
                CREDENTIAL_PATH,SCOPES
            )
            creds = flow.run_local_server(port=0)
        
        with open(TOKEN_PATH, "w") as token:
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