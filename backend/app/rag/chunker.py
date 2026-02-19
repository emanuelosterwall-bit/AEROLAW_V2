import re
from dataclasses import dataclass

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings
from app.utils.pdf_parser import ParsedDocument, extract_regulation_references


@dataclass
class ChunkMetadata:
    part: str | None = None
    chapter: str | None = None
    section: str | None = None
    subsection: str | None = None
    page_number: int | None = None
    chunk_index: int = 0
    regulation_references: list[str] | None = None


@dataclass
class DocumentChunkData:
    content: str
    metadata: ChunkMetadata


# Patterns for detecting document structure
PART_PATTERN = re.compile(r"^(PART[\s\-]+[A-Z].*)$", re.MULTILINE)
CHAPTER_PATTERN = re.compile(r"^(CHAPTER\s+\d+.*)$", re.MULTILINE | re.IGNORECASE)
SECTION_PATTERN = re.compile(r"^(\d+\.\d+(?:\.\d+)*\s+.+)$", re.MULTILINE)
SUBSECTION_PATTERN = re.compile(r"^(\d+\.\d+\.\d+(?:\.\d+)*\s+.+)$", re.MULTILINE)


class AviationChunker:
    """Chunks aviation documents while preserving hierarchical structure."""

    def __init__(self):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            separators=["\n\n\n", "\n\n", "\n", ". ", " ", ""],
        )

    def chunk_document(self, parsed_doc: ParsedDocument) -> list[DocumentChunkData]:
        chunks: list[DocumentChunkData] = []
        current_part = None
        current_chapter = None
        current_section = None

        for page in parsed_doc.pages:
            # Detect structure from headings on this page
            for heading in page.headings:
                text = heading["text"]
                if PART_PATTERN.match(text):
                    current_part = text
                    current_chapter = None
                    current_section = None
                elif CHAPTER_PATTERN.match(text):
                    current_chapter = text
                    current_section = None
                elif SECTION_PATTERN.match(text):
                    current_section = text

            # Split page text into chunks
            page_chunks = self.splitter.split_text(page.text)

            for text_chunk in page_chunks:
                if not text_chunk.strip():
                    continue

                reg_refs = extract_regulation_references(text_chunk)

                chunks.append(DocumentChunkData(
                    content=text_chunk.strip(),
                    metadata=ChunkMetadata(
                        part=current_part,
                        chapter=current_chapter,
                        section=current_section,
                        page_number=page.page_number,
                        chunk_index=len(chunks),
                        regulation_references=reg_refs if reg_refs else None,
                    ),
                ))

        return chunks


aviation_chunker = AviationChunker()
