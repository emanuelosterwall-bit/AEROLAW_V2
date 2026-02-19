import re
import uuid

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.regulation import RegulationChunk

# Pattern to match EASA regulation references
CROSS_REF_PATTERN = re.compile(
    r"(?:see\s+|refer(?:s?\s+to)?\s+|per\s+|in accordance with\s+)?"
    r"((?:Part[- ])?(?:[A-Z]{2,4})[.-](?:[A-Z]{2,4})[.-]\d{3}(?:\([a-z]\))?(?:\(\d+\))?)",
    re.IGNORECASE,
)


def detect_cross_references(text: str) -> list[str]:
    """Extract regulation cross-references from text."""
    matches = CROSS_REF_PATTERN.findall(text)
    return list(set(matches))


async def resolve_cross_references(
    references: list[str],
    db: AsyncSession,
) -> dict[str, uuid.UUID | None]:
    """Try to resolve regulation references to chunk IDs."""
    resolved = {}
    for ref in references:
        normalized = ref.upper().replace(" ", "").replace("-", ".")
        result = await db.execute(
            select(RegulationChunk.id).where(
                RegulationChunk.regulation_reference.ilike(f"%{ref}%")
            ).limit(1)
        )
        chunk = result.scalar_one_or_none()
        resolved[ref] = chunk
    return resolved
