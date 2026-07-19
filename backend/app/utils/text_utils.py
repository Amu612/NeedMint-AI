import re
import html
import unicodedata

def clean_html(text: str) -> str:
    if not text:
        return ""
    # Strip HTML tags
    clean_re = re.compile('<.*?>')
    cleaned = re.sub(clean_re, '', text)
    # Unescape HTML entities
    return html.unescape(cleaned)

def clean_urls(text: str) -> str:
    if not text:
        return ""
    # Strip URL-like patterns
    url_re = re.compile(r'https?://\S+|www\.\S+')
    return re.sub(url_re, '', text)

def normalize_whitespace(text: str) -> str:
    if not text:
        return ""
    # Replace newlines, tabs, multiple spaces with a single space
    return " ".join(text.split())

def normalize_unicode(text: str) -> str:
    if not text:
        return ""
    # NFKD normalization
    return unicodedata.normalize('NFKD', text)

def clean_text(text: str) -> str:
    if not text:
        return ""
    text = clean_html(text)
    text = clean_urls(text)
    text = normalize_unicode(text)
    text = normalize_whitespace(text)
    return text.strip()

def meets_min_length(text: str, min_length: int = 10) -> bool:
    if not text:
        return False
    return len(text.strip()) >= min_length
