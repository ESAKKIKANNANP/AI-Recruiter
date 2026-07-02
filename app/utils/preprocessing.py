import re

def clean_text(text: str) -> str:
    """Normalizes whitespace and removes special characters."""
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s.,-]', '', text)
    return text.strip().lower()
