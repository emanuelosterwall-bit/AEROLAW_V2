import asyncio
import json
import logging
import uuid
from dataclasses import dataclass, field

from openai import AsyncOpenAI, RateLimitError

from app.config import settings
from app.rag.prompts import (
    COMPLIANCE_ANALYSIS_PROMPT,
    CHAPTER_ANALYSIS_PROMPT,
    ANALYSIS_SUMMARY_PROMPT,
    QA_SYSTEM_PROMPT,
    QA_PROMPT,
)
from app.rag.retriever import hybrid_retriever

logger = logging.getLogger(__name__)

client = AsyncOpenAI(api_key=settings.openai_api_key)

DELAY_BETWEEN_CALLS = 5  # Seconds between OpenAI calls (larger per-call payloads)
MAX_CHAPTER_TOKENS = 60_000  # Approx token limit before splitting a chapter
CHARS_PER_TOKEN = 4  # Rough estimate for token counting


async def _openai_with_retry(create_fn, max_retries=6):
    """Call an OpenAI API function with exponential backoff on rate limits."""
    for attempt in range(max_retries):
        try:
            return await create_fn()
        except RateLimitError as e:
            if attempt == max_retries - 1:
                raise
            # Parse retry-after hint or use exponential backoff
            wait = min(2 ** attempt * 2, 60)
            logger.warning(
                f"Rate limited (attempt {attempt + 1}/{max_retries}), "
                f"retrying in {wait}s..."
            )
            await asyncio.sleep(wait)


# ---------------------------------------------------------------------------
# Chapter grouping
# ---------------------------------------------------------------------------

@dataclass
class ChapterGroup:
    """A group of document chunks belonging to the same chapter."""
    key: str  # Composite key like "Part A / Chapter 3"
    title: str  # Human-readable title for the chapter
    chunks: list = field(default_factory=list)  # List of DocumentChunk objects
    content: str = ""  # Reconstructed full chapter text

    @property
    def estimated_tokens(self) -> int:
        return len(self.content) // CHARS_PER_TOKEN


def group_chunks_by_chapter(chunks) -> list[ChapterGroup]:
    """Group document chunks by (part, chapter) composite key.

    Fallbacks when metadata is missing:
    - Only part set → group by (part, None)
    - Only section set → group by section
    - All null → group as "Preamble / Front Matter"
    """
    groups: dict[str, ChapterGroup] = {}
    null_chunks: list = []

    for chunk in chunks:
        part = chunk.part
        chapter = chunk.chapter
        section = chunk.section

        if part and chapter:
            key = f"{part} / {chapter}"
            title = f"{part} — {chapter}"
        elif part:
            key = f"{part} / (General)"
            title = f"{part} — General"
        elif chapter:
            key = f"(No Part) / {chapter}"
            title = chapter
        elif section:
            key = f"Section: {section}"
            title = section
        else:
            null_chunks.append(chunk)
            continue

        if key not in groups:
            groups[key] = ChapterGroup(key=key, title=title)
        groups[key].chunks.append(chunk)

    # Group consecutive null-metadata chunks as preamble
    if null_chunks:
        preamble = ChapterGroup(
            key="Preamble / Front Matter",
            title="Preamble / Front Matter",
            chunks=null_chunks,
        )
        groups = {"Preamble / Front Matter": preamble, **groups}

    # Sort chunks within each group by chunk_index, then reconstruct content
    for group in groups.values():
        group.chunks.sort(key=lambda c: c.chunk_index)
        group.content = "\n\n".join(c.content for c in group.chunks)

    return list(groups.values())


def split_oversized_group(group: ChapterGroup) -> list[ChapterGroup]:
    """Split an oversized chapter group by section metadata."""
    if group.estimated_tokens <= MAX_CHAPTER_TOKENS:
        return [group]

    # Try splitting by section within the chapter
    section_groups: dict[str, list] = {}
    for chunk in group.chunks:
        sec_key = chunk.section or "(No Section)"
        if sec_key not in section_groups:
            section_groups[sec_key] = []
        section_groups[sec_key].append(chunk)

    # If all chunks have the same section (or no section), just split by size
    if len(section_groups) <= 1:
        return _split_by_size(group)

    result = []
    for sec_key, sec_chunks in section_groups.items():
        sub = ChapterGroup(
            key=f"{group.key} / {sec_key}",
            title=f"{group.title} — {sec_key}",
            chunks=sec_chunks,
        )
        sub.chunks.sort(key=lambda c: c.chunk_index)
        sub.content = "\n\n".join(c.content for c in sub.chunks)
        result.append(sub)

    return result


def _split_by_size(group: ChapterGroup) -> list[ChapterGroup]:
    """Split a chapter group into roughly equal parts by character count."""
    max_chars = MAX_CHAPTER_TOKENS * CHARS_PER_TOKEN
    result = []
    current_chunks = []
    current_len = 0
    part_num = 1

    for chunk in group.chunks:
        chunk_len = len(chunk.content)
        if current_len + chunk_len > max_chars and current_chunks:
            sub = ChapterGroup(
                key=f"{group.key} (Part {part_num})",
                title=f"{group.title} (Part {part_num})",
                chunks=current_chunks,
            )
            sub.content = "\n\n".join(c.content for c in current_chunks)
            result.append(sub)
            current_chunks = []
            current_len = 0
            part_num += 1
        current_chunks.append(chunk)
        current_len += chunk_len

    if current_chunks:
        sub = ChapterGroup(
            key=f"{group.key} (Part {part_num})" if part_num > 1 else group.key,
            title=f"{group.title} (Part {part_num})" if part_num > 1 else group.title,
            chunks=current_chunks,
        )
        sub.content = "\n\n".join(c.content for c in current_chunks)
        result.append(sub)

    return result


# ---------------------------------------------------------------------------
# Analysis chain
# ---------------------------------------------------------------------------

class ComplianceAnalysisChain:
    """Compares operator document sections against EASA regulations."""

    async def analyze_section(
        self,
        operator_section: str,
        regulation_section: str,
    ) -> dict:
        """Legacy per-chunk analysis (kept for backward compatibility)."""
        prompt = COMPLIANCE_ANALYSIS_PROMPT.format(
            operator_section=operator_section,
            regulation_section=regulation_section,
        )
        response = await _openai_with_retry(lambda: client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.1,
        ))
        return json.loads(response.choices[0].message.content)

    async def analyze_chapter(
        self,
        chapter: ChapterGroup,
        regulation_context: str,
    ) -> dict:
        """Analyze a complete chapter against regulation context."""
        prompt = CHAPTER_ANALYSIS_PROMPT.format(
            chapter_title=chapter.title,
            chapter_content=chapter.content,
            regulation_context=regulation_context,
        )
        response = await _openai_with_retry(lambda: client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.1,
        ))
        return json.loads(response.choices[0].message.content)

    async def retrieve_regulations_for_chapter(
        self,
        chapter: ChapterGroup,
    ) -> str:
        """Multi-query regulation retrieval for a chapter.

        Query 1: Chapter title/heading (best semantic signal)
        Query 2: First 500 chars of chapter content (scope statement)
        Deduplicate and return combined regulation text.
        """
        # Query 1: chapter title
        results_title = await hybrid_retriever.retrieve(
            query=chapter.title,
            top_k=8,
            search_regulations=True,
        )

        # Query 2: first 500 chars of content
        content_query = chapter.content[:500]
        results_content = await hybrid_retriever.retrieve(
            query=content_query,
            top_k=8,
            search_regulations=True,
        )

        # Deduplicate by content (chunk ID not always available in dict results)
        seen_contents = set()
        combined = []
        for r in results_title + results_content:
            content_key = r["content"][:200]  # Use first 200 chars as dedup key
            if content_key not in seen_contents:
                seen_contents.add(content_key)
                combined.append(r)

        # Sort by score (RRF score from hybrid search) and take top 12
        combined.sort(key=lambda r: r.get("score", 0), reverse=True)
        top_results = combined[:12]

        if not top_results:
            return ""

        return "\n\n---\n\n".join(r["content"] for r in top_results)

    async def generate_summary(self, gap_assessments: list[dict]) -> dict:
        prompt = ANALYSIS_SUMMARY_PROMPT.format(
            gap_assessments=json.dumps(gap_assessments, indent=2),
        )
        response = await _openai_with_retry(lambda: client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.1,
        ))
        return json.loads(response.choices[0].message.content)

    async def run_full_analysis(self, document_id: uuid.UUID) -> dict:
        """Run a complete chapter-based compliance analysis for a document."""
        from app.models.database import async_session
        from app.models.document import DocumentChunk
        from sqlalchemy import select

        # 1. Load ALL chunks (no sampling)
        async with async_session() as db:
            result = await db.execute(
                select(DocumentChunk)
                .where(DocumentChunk.document_id == document_id)
                .order_by(DocumentChunk.chunk_index)
            )
            doc_chunks = list(result.scalars().all())

        logger.info(f"Loaded {len(doc_chunks)} chunks for document {document_id}")

        # 2. Group by chapter
        chapter_groups = group_chunks_by_chapter(doc_chunks)
        logger.info(f"Grouped into {len(chapter_groups)} chapters")

        # 3. Split oversized groups
        final_groups = []
        for group in chapter_groups:
            final_groups.extend(split_oversized_group(group))

        if len(final_groups) != len(chapter_groups):
            logger.info(
                f"After splitting oversized chapters: {len(final_groups)} groups"
            )

        # 4. Analyze each chapter group
        all_gap_items = []
        chapter_summaries = []

        for i, chapter in enumerate(final_groups):
            logger.info(
                f"Analyzing chapter {i + 1}/{len(final_groups)}: {chapter.title}"
            )

            # Retrieve regulations via multi-query
            regulation_context = await self.retrieve_regulations_for_chapter(chapter)

            if not regulation_context:
                logger.warning(
                    f"No regulations found for chapter: {chapter.title}, skipping"
                )
                continue

            # Analyze the full chapter
            assessment = await self.analyze_chapter(chapter, regulation_context)

            # Collect chapter-level summary for the final summary
            chapter_summaries.append({
                "chapter": chapter.title,
                "status": assessment.get("chapter_compliance_status", "not_addressed"),
                "score": assessment.get("chapter_score", 0),
                "gap_count": len(assessment.get("gaps", [])),
            })

            # Tag each gap with chapter_group and collect
            for gap in assessment.get("gaps", []):
                gap["chapter_group"] = chapter.title
                # Ensure required fields have defaults
                gap.setdefault("compliance_status", gap.get("status", "not_addressed"))
                gap.setdefault("risk_level", "medium")
                gap.setdefault("document_section", chapter.title)
                all_gap_items.append(gap)

            # Delay between calls to stay under rate limits
            if i < len(final_groups) - 1:
                await asyncio.sleep(DELAY_BETWEEN_CALLS)

        # 5. Generate overall summary
        logger.info("Generating analysis summary...")
        summary_input = chapter_summaries + all_gap_items
        summary = await self.generate_summary(summary_input)

        return {
            "overall_score": summary.get("overall_score", 0),
            "summary": summary.get("summary", ""),
            "gaps": all_gap_items,
        }


    async def run_chapter_analysis(self, document_id: uuid.UUID, chapter_key: str) -> dict:
        """Run compliance analysis for a single chapter of a document."""
        from app.models.database import async_session
        from app.models.document import DocumentChunk
        from sqlalchemy import select

        # 1. Load chunks
        async with async_session() as db:
            result = await db.execute(
                select(DocumentChunk)
                .where(DocumentChunk.document_id == document_id)
                .order_by(DocumentChunk.chunk_index)
            )
            doc_chunks = list(result.scalars().all())

        # 2. Group by chapter and find the matching one
        chapter_groups = group_chunks_by_chapter(doc_chunks)
        target = None
        for group in chapter_groups:
            if group.key == chapter_key:
                target = group
                break

        if target is None:
            raise ValueError(f"Chapter '{chapter_key}' not found in document")

        # 3. Split if oversized
        sub_groups = split_oversized_group(target)

        # 4. Analyze each sub-group (usually just 1)
        all_gap_items = []
        chapter_scores = []

        for sub in sub_groups:
            logger.info(f"Analyzing chapter: {sub.title}")

            regulation_context = await self.retrieve_regulations_for_chapter(sub)
            if not regulation_context:
                logger.warning(f"No regulations found for chapter: {sub.title}, skipping")
                continue

            assessment = await self.analyze_chapter(sub, regulation_context)

            chapter_scores.append(assessment.get("chapter_score", 0))

            for gap in assessment.get("gaps", []):
                gap["chapter_group"] = sub.title
                gap.setdefault("compliance_status", gap.get("status", "not_addressed"))
                gap.setdefault("risk_level", "medium")
                gap.setdefault("document_section", sub.title)
                all_gap_items.append(gap)

        # 5. Compute score directly from chapter assessment (no summary GPT call)
        overall_score = sum(chapter_scores) / len(chapter_scores) if chapter_scores else 0

        # Build a simple summary from the chapter status
        status_label = "compliant" if overall_score >= 80 else "partially compliant" if overall_score >= 50 else "non-compliant"
        summary = (
            f"Chapter \"{target.title}\" scored {overall_score:.0f}% — {status_label}. "
            f"{len(all_gap_items)} gap(s) identified."
        )

        return {
            "overall_score": overall_score,
            "summary": summary,
            "gaps": all_gap_items,
        }


class QAChain:
    """Answers compliance questions with regulatory context."""

    async def answer(self, question: str, conversation_history: list[dict]) -> dict:
        # Retrieve relevant context
        results = await hybrid_retriever.retrieve(
            query=question,
            top_k=8,
            search_regulations=True,
        )

        # Also search document chunks
        doc_results = await hybrid_retriever.retrieve(
            query=question,
            top_k=4,
            search_regulations=False,
        )
        results.extend(doc_results)

        context = "\n\n---\n\n".join(r["content"] for r in results)

        history_text = ""
        for msg in conversation_history[-6:]:
            history_text += f"{msg['role'].upper()}: {msg['content']}\n\n"

        prompt = QA_PROMPT.format(
            context=context,
            history=history_text or "No previous conversation.",
            question=question,
        )

        response = await _openai_with_retry(lambda: client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": QA_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        ))

        answer_text = response.choices[0].message.content

        sources = [
            {"content": r["content"][:200], "score": r["score"]}
            for r in results[:5]
        ]

        return {
            "answer": answer_text,
            "sources": sources,
        }


compliance_chain = ComplianceAnalysisChain()
qa_chain = QAChain()
