# dependencies
from modules.gmail_service import gmail_service, get_yesterday_emails
from modules.summarizer import summarize
from modules.formatter import markdown_to_html, wrap_html
from modules.sender import send_email
import json
from config import DEFAULT_RECEIVER, SUMMARY_SUBJECT

if __name__ == "__main__":
    service = gmail_service()
    emails = get_yesterday_emails(service=service)

    if not emails:
        print("No Emails Found")
    else:
        print("📩 Input emails to Gemini (truncated to 200 words each):")
        print(json.dumps(emails, indent=2, ensure_ascii=False))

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
            to=DEFAULT_RECEIVER,
            subject=SUMMARY_SUBJECT,
            html_content=summary_html
        )