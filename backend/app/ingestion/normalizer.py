import re
import unicodedata

_REPEATED_PUNCTUATION = re.compile(r"([।,\.;:!?%])\1+", flags=re.UNICODE)
_WHITESPACE = re.compile(r"[^\S\r\n]+", flags=re.UNICODE)
_NEWLINES = re.compile(r"\n{3,}", flags=re.UNICODE)


def normalize_nepali_text(text: str) -> str:
    normalized = unicodedata.normalize("NFC", text)
    normalized = normalized.replace("\r\n", "\n").replace("\r", "\n")
    normalized = _WHITESPACE.sub(" ", normalized)
    normalized = _NEWLINES.sub("\n\n", normalized)
    normalized = normalized.strip()
    normalized = _REPEATED_PUNCTUATION.sub(r"\1", normalized)
    normalized = re.sub(r"[ \t]+\n", "\n", normalized)
    normalized = re.sub(r"\n[ \t]+", "\n", normalized)
    return normalized