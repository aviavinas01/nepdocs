import re
from dataclasses import dataclass

FISCAL_YEAR_RE = re.compile(
    r"(20[0-9]{2}/?[0-9]{2,4}|[0-9]{4}/?[0-9]{2})"
)
SECTION_RE = re.compile(
    r"(?:दफा|धारा|section|sec\.?)\s*[.:]?\s*([0-9०-९]+(?:\.[0-9०-९]+)?)",
    re.I,
)


@dataclass(frozen=True)
class ProcessedQuery:
    text: str
    language: str
    fiscal_year: str | None
    section_number: str | None
    keywords: list[str]


class QueryProcessor:
    def process(self, text: str) -> ProcessedQuery:
        devnagari_count = sum(0x0900 <= ord(char) <= 0x097F for char in text)
        latin_count = sum(char.isascii() and char.isalpha() for char in text)
        if devnagari_count and latin_count:
            language = "mixed"
        elif devnagari_count:
            language = "ne"
        else:
            language = "en"

        fiscal_match = FISCAL_YEAR_RE.search(text)
        fiscal_year = fiscal_match.group(1) if fiscal_match else None
        section_match = SECTION_RE.search(text)
        section_number = section_match.group(1) if section_match else None
        keywords = [
            token
            for token in re.findall(r"[^\W_]+", text, flags=re.UNICODE)
            if len(token) > 1
        ]
        return ProcessedQuery(
            text=text,
            language=language,
            fiscal_year=fiscal_year,
            section_number=section_number,
            keywords=keywords,
        )
