# dependencies
from modules.gmail_service import gmail_service, get_yesterday_emails,fetch_emails
from modules.summarizer import summarize
from modules.formatter import markdown_to_html, wrap_html
from modules.sender import send_email, send_summary_smtp
import json
from datetime import datetime, timedelta
from config import DEFAULT_RECEIVER, SUMMARY_SUBJECT, EMAIL_METHOD, IMAP_SERVER, SMTP_PORT, SMTP_SERVER, EMAIL_USER, EMAIL_PASS

if __name__ == "__main__":
    # fetch emails depending on the method
    if EMAIL_METHOD == "GMAIL":
        print("Fetching using GMAIL API")
        service = gmail_service()
        emails = get_yesterday_emails(service=service)
    elif EMAIL_METHOD == "IMAP":
        print("Fetching using IMAP")
        yesterday = datetime.now() - timedelta(days=1)
        since_date = yesterday.strftime("%d-%b-%Y")
        emails = fetch_emails(
            imap_server=IMAP_SERVER,
            email_user=EMAIL_USER,
            email_pass=EMAIL_PASS,
            since=since_date
        )
        if not emails:
            print("No emails received Yesterday")
    else:
        raise ValueError(f"Unknown EMAIL_METHOD: {EMAIL_METHOD}")

    if not emails:
        print("No Emails Found")
    else:
        print("📩 Input emails to Gemini (truncated to 200 words each):")
        print(json.dumps(emails, indent=2, ensure_ascii=False))

        # structured for gemini
        structured_text = "\n\n".join(
            [f"Subject: {email['subject']}\nBody: {email['body']}" for email in emails]
        )

        # generate summary
        summary_md = summarize(structured_text)
        print("\n🔎 Summary yesterday emails:")
        print(summary_md)

        # format to html
        summary_html = markdown_to_html(summary_md)
        summary_html = wrap_html(summary_html)

        # sent summary depending on the methode
        if EMAIL_METHOD == "GMAIL":
            send_email(
                service,
                to=DEFAULT_RECEIVER,
                subject=SUMMARY_SUBJECT,
                html_content=summary_html
            )
        elif EMAIL_METHOD == "IMAP":
            send_summary_smtp(
                smtp_server=SMTP_SERVER,
                smtp_port=SMTP_PORT,
                email_user=EMAIL_USER,
                email_pass=EMAIL_PASS,
                to=DEFAULT_RECEIVER,
                subject=SUMMARY_SUBJECT,
                html_content=summary_html
            )
        
        print(f"\n✅ Summary sent via {EMAIL_METHOD}")