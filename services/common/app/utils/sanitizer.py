import re
import html

def sanitize_text(text: str, max_length: int = 10000) -> str:
    if not text:
        return ""
    text = str(text)[:max_length]
    text = html.escape(text)
    return text.strip()

def sanitize_html(text: str) -> str:
    if not text:
        return ""
    text = html.escape(text)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    return text.strip()

def validate_email(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email.strip())) if email else False

def validate_url(url: str) -> bool:
    pattern = r"^https?://[^\s/$.?#].[^\s]*$"
    return bool(re.match(pattern, url.strip())) if url else False
