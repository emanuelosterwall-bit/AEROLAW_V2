import uuid

from app.rag.embeddings import generate_single_embedding
from app.rag.vectorstore import hybrid_search


class HybridRetriever:
    """Combines semantic vector search with keyword BM25-like search via RRF."""

    async def retrieve(
        self,
        query: str,
        top_k: int = 10,
        document_id: uuid.UUID | None = None,
        search_regulations: bool = False,
    ) -> list[dict]:
        query_embedding = await generate_single_embedding(query)

        table = "regulation_chunks" if search_regulations else "document_chunks"
        doc_id = None if search_regulations else document_id

        results = await hybrid_search(
            query=query,
            query_embedding=query_embedding,
            table=table,
            document_id=doc_id,
            top_k=top_k,
        )
        return results

    async def retrieve_both(
        self,
        query: str,
        document_id: uuid.UUID,
        top_k: int = 5,
    ) -> dict:
        """Retrieve from both document chunks and regulation chunks."""
        query_embedding = await generate_single_embedding(query)

        doc_results = await hybrid_search(
            query=query,
            query_embedding=query_embedding,
            table="document_chunks",
            document_id=document_id,
            top_k=top_k,
        )

        reg_results = await hybrid_search(
            query=query,
            query_embedding=query_embedding,
            table="regulation_chunks",
            top_k=top_k,
        )

        return {
            "document_chunks": doc_results,
            "regulation_chunks": reg_results,
        }


hybrid_retriever = HybridRetriever()
