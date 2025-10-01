from bs4 import BeautifulSoup
import re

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