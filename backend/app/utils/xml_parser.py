"""
Parser for EASA Easy Access Rules XML export files.

The EASA XML export is an Office Open XML (Word) package containing:
1. /customXml/item1.xml - EASA metadata with <er:topic> elements (sdt-id, ERulesId, TypeOfContent, etc.)
2. /word/document.xml - Word body with <w:sdt> structured document tags containing the actual text

Each <er:topic sdt-id="X"> maps to a <w:sdt> with <w:id w:val="X"> in the Word body.
"""
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

PKG = "{http://schemas.microsoft.com/office/2006/xmlPackage}"
ER = "{http://www.easa.europa.eu/erules-export}"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


@dataclass
class RegulationTopic:
    sdt_id: str
    erules_id: str
    source_title: str
    type_of_content: str
    regulatory_source: str
    regulatory_subject: str
    parent_ir: str
    content: str = ""


@dataclass
class ParsedRegulation:
    name: str
    topics: list[RegulationTopic]
    metadata: dict


def _extract_sdt_text(sdt_element: ET.Element) -> str:
    """Extract all text from a Word SDT element's content."""
    texts = []
    for t_elem in sdt_element.iter(f"{W}t"):
        if t_elem.text:
            texts.append(t_elem.text)
    return " ".join(texts).strip()


def _get_sdt_id(sdt_element: ET.Element) -> str | None:
    """Get the id from an SDT's properties."""
    sdt_pr = sdt_element.find(f"{W}sdtPr")
    if sdt_pr is not None:
        id_elem = sdt_pr.find(f"{W}id")
        if id_elem is not None:
            return id_elem.get(f"{W}val")
    return None


def parse_easa_xml(file_path: str) -> ParsedRegulation:
    """Parse an EASA Easy Access Rules XML file."""
    tree = ET.parse(file_path)
    root = tree.getroot()

    # Step 1: Extract EASA topic metadata from customXml
    topic_metadata: dict[str, dict] = {}
    source_title = "EASA Regulation"

    for part in root.findall(f"{PKG}part"):
        name = part.get(f"{PKG}name", "")
        if "customXml/item" in name and "Props" not in name:
            xml_data = part.find(f"{PKG}xmlData")
            if xml_data is None or len(xml_data) == 0:
                continue
            child = xml_data[0]
            if "erules" not in child.tag.lower() and "easa" not in child.tag.lower():
                continue

            # Found the EASA metadata part
            doc_title = child.get("source-title", "")
            if doc_title:
                source_title = doc_title

            for topic_elem in child.iter():
                tag = topic_elem.tag.split("}")[-1] if "}" in topic_elem.tag else topic_elem.tag
                if tag != "topic":
                    continue

                sdt_id = topic_elem.get("sdt-id", "")
                if not sdt_id:
                    continue

                topic_metadata[sdt_id] = {
                    "sdt_id": sdt_id,
                    "erules_id": topic_elem.get("ERulesId", ""),
                    "source_title": topic_elem.get("source-title", ""),
                    "type_of_content": topic_elem.get("TypeOfContent", "").strip("; "),
                    "regulatory_source": topic_elem.get("RegulatorySource", "").strip("; "),
                    "regulatory_subject": topic_elem.get("RegulatorySubject", "").strip("; "),
                    "parent_ir": topic_elem.get("ParentIR", "").strip("; "),
                }
            break

    print(f"  Topic metadata entries: {len(topic_metadata)}")

    # Step 2: Extract text content from Word body SDTs
    sdt_content: dict[str, str] = {}

    for part in root.findall(f"{PKG}part"):
        name = part.get(f"{PKG}name", "")
        if name != "/word/document.xml":
            continue

        xml_data = part.find(f"{PKG}xmlData")
        if xml_data is None or len(xml_data) == 0:
            continue

        doc_elem = xml_data[0]
        body = doc_elem.find(f"{W}body")
        if body is None:
            continue

        for child in body:
            tag = child.tag.split("}")[-1] if "}" in child.tag else child.tag
            if tag != "sdt":
                continue

            sdt_id = _get_sdt_id(child)
            if sdt_id:
                text = _extract_sdt_text(child)
                if text:
                    sdt_content[sdt_id] = text
        break

    print(f"  SDT content blocks: {len(sdt_content)}")

    # Step 3: Merge metadata with content
    topics = []
    for sdt_id, meta in topic_metadata.items():
        content = sdt_content.get(sdt_id, "")
        if not content or len(content) < 20:
            continue

        topics.append(RegulationTopic(
            sdt_id=meta["sdt_id"],
            erules_id=meta["erules_id"],
            source_title=meta["source_title"],
            type_of_content=meta["type_of_content"],
            regulatory_source=meta["regulatory_source"],
            regulatory_subject=meta["regulatory_subject"],
            parent_ir=meta["parent_ir"],
            content=content,
        ))

    # Collect content types
    content_types = list(set(t.type_of_content for t in topics if t.type_of_content))

    return ParsedRegulation(
        name=source_title,
        topics=topics,
        metadata={
            "topic_count": len(topics),
            "content_types": content_types,
            "format": "easa_xml",
        },
    )


MAX_CHUNK_CHARS = 4000  # ~1000 tokens per chunk for good retrieval granularity


def _split_text(text: str, max_chars: int = MAX_CHUNK_CHARS) -> list[str]:
    """Split long text into smaller chunks, preferring sentence boundaries."""
    if len(text) <= max_chars:
        return [text]

    chunks = []
    remaining = text
    while remaining:
        if len(remaining) <= max_chars:
            chunks.append(remaining)
            break

        # Try to split at a sentence boundary
        split_at = remaining.rfind(". ", 0, max_chars)
        if split_at < max_chars // 2:
            # No good sentence boundary, split at space
            split_at = remaining.rfind(" ", 0, max_chars)
        if split_at < max_chars // 2:
            # No good space, hard split
            split_at = max_chars

        chunks.append(remaining[: split_at + 1].strip())
        remaining = remaining[split_at + 1 :].strip()

    return chunks


def topics_to_chunks(topics: list[RegulationTopic]) -> list[dict]:
    """Convert parsed topics into chunk dicts ready for embedding and storage."""
    chunks = []

    for topic in topics:
        # Skip non-regulatory content
        skip_types = {"Disclaimer", "Note from the editor", "Table of contents",
                      "Incorporated amendments", "Easy access rules"}
        if topic.type_of_content in skip_types:
            continue

        # Build regulation reference
        reg_ref = topic.regulatory_source or topic.source_title or topic.erules_id

        # Determine part/subpart from regulatory source
        part = None
        subpart = None
        if topic.regulatory_source and topic.regulatory_source != "n/a":
            parts = topic.regulatory_source.replace("-", ".").split(".")
            if len(parts) >= 1:
                part = parts[0]
            if len(parts) >= 2:
                subpart = ".".join(parts[:2])

        # Split large topics into smaller chunks
        text_chunks = _split_text(topic.content)

        for text_chunk in text_chunks:
            chunks.append({
                "content": text_chunk,
                "regulation_reference": reg_ref,
                "part": part,
                "subpart": subpart,
                "section": topic.source_title,
                "amm_gm_type": topic.type_of_content if topic.type_of_content in ("AMC", "GM") else None,
                "erules_id": topic.erules_id,
                "parent_ir": topic.parent_ir,
            })

    return chunks
