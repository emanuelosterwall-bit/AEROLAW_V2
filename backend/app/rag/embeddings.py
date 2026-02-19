import asyncio
import logging

from openai import AsyncOpenAI, RateLimitError

from app.config import settings

logger = logging.getLogger(__name__)

client = AsyncOpenAI(api_key=settings.openai_api_key)

BATCH_SIZE = 50
MAX_CHARS = 28000  # ~7000 tokens, safely under 8192 token limit


def _truncate(text: str) -> str:
    """Truncate text to fit within the embedding model's token limit."""
    if len(text) <= MAX_CHARS:
        return text
    return text[:MAX_CHARS]


async def _embed_with_retry(create_fn, max_retries=6):
    """Call embedding API with exponential backoff on rate limits."""
    for attempt in range(max_retries):
        try:
            return await create_fn()
        except RateLimitError:
            if attempt == max_retries - 1:
                raise
            wait = min(2 ** attempt * 2, 60)
            logger.warning(f"Embedding rate limited, retrying in {wait}s...")
            await asyncio.sleep(wait)


async def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for a list of texts in batches."""
    all_embeddings = []
    truncated = [_truncate(t) for t in texts]
    total_batches = (len(truncated) + BATCH_SIZE - 1) // BATCH_SIZE

    for i in range(0, len(truncated), BATCH_SIZE):
        batch = truncated[i : i + BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1
        logger.info(f"Embedding batch {batch_num}/{total_batches} ({len(batch)} texts)")
        response = await _embed_with_retry(lambda b=batch: client.embeddings.create(
            model=settings.openai_embedding_model,
            input=b,
        ))
        batch_embeddings = [item.embedding for item in response.data]
        all_embeddings.extend(batch_embeddings)

    logger.info(f"Generated {len(all_embeddings)} embeddings total")
    return all_embeddings


async def generate_single_embedding(text: str) -> list[float]:
    """Generate embedding for a single text."""
    response = await _embed_with_retry(lambda: client.embeddings.create(
        model=settings.openai_embedding_model,
        input=_truncate(text),
    ))
    return response.data[0].embedding
