import re


def safe_slug(text: str) -> str:
    s = text.lower().strip()
    s = re.sub(r"[^a-z0-9 ]+", "", s)
    s = re.sub(r"\s+", "_", s)
    return s or "blog"