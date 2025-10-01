import email
import base64
from email.mime.text import MIMEText
import smtplib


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

def send_summary_smtp(smtp_server, smtp_port, email_user, email_pass, to, subject, html_content):
    msg = MIMEText(html_content, "html")
    msg["From"] = email_user
    msg["To"] = to
    msg["Subject"] = subject

    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(email_user, email_pass)
        server.send_message(msg)
