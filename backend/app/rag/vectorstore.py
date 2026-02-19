import logging
import uuid

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import async_session
from app.models.document import DocumentChunk

logger = logging.getLogger(__name__)

DB_BATCH_SIZE = 100


async def store_document_chunks(
    document_id: uuid.UUID,
    chunks: list[dict],
    db: AsyncSession,
) -> int:
    """Store document chunks with embeddings and search vectors."""
    for i in range(0, len(chunks), DB_BATCH_SIZE):
        batch = chunks[i : i + DB_BATCH_SIZE]
        for chunk in batch:
            db_chunk = DocumentChunk(
                document_id=document_id,
                content=chunk["content"],
                embedding=chunk["embedding"],
                part=chunk.get("part"),
                chapter=chunk.get("chapter"),
                section=chunk.get("section"),
                subsection=chunk.get("subsection"),
                page_number=chunk.get("page_number"),
                chunk_index=chunk["chunk_index"],
            )
            db.add(db_chunk)
        await db.flush()
        logger.info(f"Stored {min(i + DB_BATCH_SIZE, len(chunks))}/{len(chunks)} chunks")

    await db.commit()

    # Update tsvector search columns
    await db.execute(text(
        "UPDATE document_chunks SET search_vector = to_tsvector('english', content) "
        "WHERE document_id = :doc_id AND search_vector IS NULL"
    ), {"doc_id": document_id})
    await db.commit()

    return len(chunks)


def _embedding_literal(embedding: list[float]) -> str:
    """Convert embedding list to a PostgreSQL vector literal string."""
    return "'[" + ",".join(f"{x:.8f}" for x in embedding) + "]'::vector"


async def hybrid_search(
    query: str,
    query_embedding: list[float],
    table: str = "document_chunks",
    document_id: uuid.UUID | None = None,
    top_k: int = 10,
) -> list[dict]:
    """Hybrid search combining dense (vector) and sparse (tsvector) retrieval with RRF."""
    async with async_session() as db:
        vec_literal = _embedding_literal(query_embedding)

        doc_filter = ""
        params: dict = {"query": query, "top_k": top_k}

        if document_id and table == "document_chunks":
            doc_filter = "AND document_id = :doc_id"
            params["doc_id"] = str(document_id)

        # Note: vec_literal is safe to inline — it comes from our own embedding model,
        # not user input. We inline it because asyncpg doesn't support ::vector casts
        # on bound parameters.
        rrf_query = text(f"""
            WITH dense AS (
                SELECT id, content,
                    ROW_NUMBER() OVER (ORDER BY embedding <=> {vec_literal}) AS rank
                FROM {table}
                WHERE embedding IS NOT NULL {doc_filter}
                ORDER BY embedding <=> {vec_literal}
                LIMIT 20
            ),
            sparse AS (
                SELECT id, content,
                    ROW_NUMBER() OVER (ORDER BY ts_rank_cd(search_vector, plainto_tsquery('english', :query)) DESC) AS rank
                FROM {table}
                WHERE search_vector @@ plainto_tsquery('english', :query) {doc_filter}
                ORDER BY ts_rank_cd(search_vector, plainto_tsquery('english', :query)) DESC
                LIMIT 20
            )
            SELECT
                COALESCE(d.id, s.id) AS id,
                COALESCE(d.content, s.content) AS content,
                COALESCE(1.0 / (60 + d.rank), 0) + COALESCE(1.0 / (60 + s.rank), 0) AS rrf_score
            FROM dense d
            FULL OUTER JOIN sparse s ON d.id = s.id
            ORDER BY rrf_score DESC
            LIMIT :top_k
        """)

        result = await db.execute(rrf_query, params)
        rows = result.fetchall()

        return [
            {"id": str(row[0]), "content": row[1], "score": float(row[2])}
            for row in rows
        ]
