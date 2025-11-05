import re

_BAD_PATTERNS = [
    r"\b(?:fuck|f\*+k|shit|bitch|asshole|bastard)\b",
    # add more responsibly as needed
]
_BAD_RE = re.compile("|".join(_BAD_PATTERNS), re.IGNORECASE)

def is_offensive(text: str) -> bool:
    if not text:
        return False
    return _BAD_RE.search(text) is not None

def sanitize(text: str) -> str:
    if not text:
        return text
    return _BAD_RE.sub("[redacted]", text)
