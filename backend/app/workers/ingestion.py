import asyncio
import uuid
import logging
from pathlib import Path

from app.config import settings
from app.models.database import async_session
from app.models.document import Document
from app.utils.pdf_parser import parse_pdf
from app.rag.chunker import aviation_chunker
from app.rag.embeddings import generate_embeddings
from app.rag.vectorstore import store_document_chunks
from app.rag.chain import compliance_chain
from app.services.analysis_service import analysis_service

logger = logging.getLogger(__name__)


async def process_document(document_id: uuid.UUID):
    """Background task: parse, chunk, embed, and store a document."""
    async with async_session() as db:
        try:
            # Load document record
            doc = await db.get(Document, document_id)
            if not doc:
                logger.error(f"Document {document_id} not found")
                return

            file_path = Path(settings.upload_dir) / doc.filename

            # Parse PDF — run in thread to avoid blocking the event loop
            logger.info(f"Parsing document: {doc.original_name}")
            parsed = await asyncio.to_thread(parse_pdf, str(file_path))
            logger.info(f"Parsed {len(parsed.pages)} pages")

            # Chunk with structure preservation
            logger.info("Chunking document...")
            chunk_data = await asyncio.to_thread(aviation_chunker.chunk_document, parsed)
            logger.info(f"Created {len(chunk_data)} chunks")

            if not chunk_data:
                doc.status = "error"
                doc.error_message = "No content could be extracted from the document"
                await db.commit()
                return

            # Generate embeddings
            logger.info(f"Generating embeddings for {len(chunk_data)} chunks...")
            texts = [c.content for c in chunk_data]
            embeddings = await generate_embeddings(texts)

            # Prepare chunks for storage
            chunks_to_store = []
            for i, (chunk, embedding) in enumerate(zip(chunk_data, embeddings)):
                chunks_to_store.append({
                    "content": chunk.content,
                    "embedding": embedding,
                    "part": chunk.metadata.part,
                    "chapter": chunk.metadata.chapter,
                    "section": chunk.metadata.section,
                    "subsection": chunk.metadata.subsection,
                    "page_number": chunk.metadata.page_number,
                    "chunk_index": i,
                })

            # Store in database
            logger.info(f"Storing {len(chunks_to_store)} chunks in database...")
            stored_count = await store_document_chunks(document_id, chunks_to_store, db)

            # Update document status
            doc.status = "ready"
            doc.chunk_count = stored_count
            await db.commit()

            logger.info(f"Document {doc.original_name} processed: {stored_count} chunks")

        except Exception as e:
            logger.exception(f"Error processing document {document_id}: {e}")
            try:
                doc = await db.get(Document, document_id)
                if doc:
                    doc.status = "error"
                    doc.error_message = str(e)[:500]
                    await db.commit()
            except Exception:
                logger.exception("Failed to update document error status")


async def run_compliance_analysis(analysis_id: uuid.UUID, chapter_key: str | None = None):
    """Background task: run compliance analysis on a document."""
    async with async_session() as db:
        try:
            from app.models.analysis import ComplianceAnalysis
            analysis = await db.get(ComplianceAnalysis, analysis_id)
            if not analysis:
                logger.error(f"Analysis {analysis_id} not found")
                return

            if chapter_key:
                logger.info(f"Analyzing chapter '{chapter_key}' for analysis {analysis_id}")
                result = await compliance_chain.run_chapter_analysis(analysis.document_id, chapter_key)
            else:
                logger.info(f"Running full compliance analysis {analysis_id}")
                result = await compliance_chain.run_full_analysis(analysis.document_id)

            # Map gap assessments to GapItem format
            gap_items = []
            for gap in result.get("gaps", []):
                gap_items.append({
                    "document_section": gap.get("document_section"),
                    "regulation_reference": gap.get("regulation_reference"),
                    "status": gap.get("compliance_status", "not_addressed"),
                    "risk_level": gap.get("risk_level", "medium"),
                    "gap_description": gap.get("gap_description"),
                    "recommendation": gap.get("recommendation"),
                    "chapter_group": gap.get("chapter_group"),
                })

            await analysis_service.complete_analysis(
                analysis_id=analysis_id,
                score=result.get("overall_score", 0),
                summary=result.get("summary", ""),
                gaps=gap_items,
                db=db,
            )

            logger.info(f"Analysis {analysis_id} completed")

        except Exception as e:
            logger.exception(f"Error running analysis {analysis_id}: {e}")
            analysis = await db.get(ComplianceAnalysis, analysis_id)
            if analysis:
                analysis.status = "error"
                error_msg = str(e)
                if "rate_limit" in error_msg.lower() or "429" in error_msg:
                    analysis.summary = (
                        "Analysis failed due to OpenAI rate limits. "
                        "Please wait a minute and try again."
                    )
                else:
                    analysis.summary = f"Analysis failed: {error_msg[:500]}"
                await db.commit()
