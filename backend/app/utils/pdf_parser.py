import re
from dataclasses import dataclass

import fitz  # pymupdf


@dataclass
class ParsedPage:
    page_number: int
    text: str
    headings: list[dict]


@dataclass
class ParsedDocument:
    pages: list[ParsedPage]
    full_text: str
    metadata: dict


# Common EASA/aviation heading patterns
HEADING_PATTERNS = [
    re.compile(r"^(PART[\s\-]+[A-Z]+.*)$", re.MULTILINE),
    re.compile(r"^(CHAPTER\s+\d+.*)$", re.MULTILINE | re.IGNORECASE),
    re.compile(r"^(SECTION\s+\d+.*)$", re.MULTILINE | re.IGNORECASE),
    re.compile(r"^(\d+\.\d+(?:\.\d+)*\s+.+)$", re.MULTILINE),
    re.compile(r"^([A-Z]{2,3}\.\w+\.\d+.*)$", re.MULTILINE),  # e.g., ORO.GEN.200
]

# Regulation reference pattern
REG_REF_PATTERN = re.compile(
    r"(?:Part[- ])?(?:[A-Z]{2,4})[.-](?:[A-Z]{2,4})[.-]\d{3}(?:\([a-z]\))?(?:\(\d+\))?",
)


def parse_pdf(file_path: str) -> ParsedDocument:
    doc = fitz.open(file_path)
    pages = []

    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text()

        headings = []
        for pattern in HEADING_PATTERNS:
            for match in pattern.finditer(text):
                headings.append({
                    "text": match.group(1).strip(),
                    "position": match.start(),
                })

        pages.append(ParsedPage(
            page_number=page_num + 1,
            text=text,
            headings=sorted(headings, key=lambda h: h["position"]),
        ))

    full_text = "\n\n".join(p.text for p in pages)
    doc.close()

    return ParsedDocument(
        pages=pages,
        full_text=full_text,
        metadata={"page_count": len(pages)},
    )


def extract_regulation_references(text: str) -> list[str]:
    return list(set(REG_REF_PATTERN.findall(text)))
