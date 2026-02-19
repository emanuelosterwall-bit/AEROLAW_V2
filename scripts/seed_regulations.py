"""
Seed script to load EASA regulations into the database.

Supports both XML (preferred) and PDF formats.

Usage:
    python scripts/seed_regulations.py <file_path> --name "Regulation Name"

Examples:
    python scripts/seed_regulations.py /data/regulations/air_ops.xml --name "Easy Access Rules for Air Operations"
    python scripts/seed_regulations.py /data/regulations/part_oro.pdf --name "Part-ORO" --short-name "ORO"
"""
import asyncio
import argparse
import sys
import os

# Add backend to path (works both locally and inside Docker container)
backend_path = os.path.join(os.path.dirname(__file__), "..", "backend")
if os.path.isdir(backend_path):
    sys.path.insert(0, backend_path)
else:
    # Inside Docker, backend code is at /app
    sys.path.insert(0, "/app")

from app.config import settings
from app.models.database import async_session, engine, Base
from app.models.regulation import Regulation, RegulationChunk
from app.rag.embeddings import generate_embeddings
from sqlalchemy import text


async def seed_from_xml(file_path: str, name: str, short_name: str = None):
    """Load an EASA Easy Access Rules XML file."""
    from app.utils.xml_parser import parse_easa_xml, topics_to_chunks

    print(f"Parsing XML: {file_path}")
    parsed = parse_easa_xml(file_path)
    print(f"  Regulation: {parsed.name}")
    print(f"  Topics found: {parsed.metadata['topic_count']}")
    print(f"  Content types: {', '.join(parsed.metadata['content_types'])}")

    # Use parsed name if user didn't provide one
    reg_name = name or parsed.name

    # Convert topics to chunks
    print("Converting topics to chunks...")
    chunks = topics_to_chunks(parsed.topics)
    chunks = [c for c in chunks if len(c["content"].strip()) >= 20]
    print(f"  Usable chunks: {len(chunks)}")

    if not chunks:
        print("ERROR: No usable content found in the XML file.")
        return

    # Generate embeddings in batches
    print(f"Generating embeddings for {len(chunks)} chunks...")
    texts = [c["content"] for c in chunks]
    embeddings = await generate_embeddings(texts)
    print("  Embeddings generated.")

    # Store in database
    async with async_session() as db:
        regulation = Regulation(
            name=reg_name,
            short_name=short_name,
        )
        db.add(regulation)
        await db.flush()

        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            db_chunk = RegulationChunk(
                regulation_id=regulation.id,
                content=chunk["content"],
                embedding=embedding,
                regulation_reference=chunk.get("regulation_reference"),
                part=chunk.get("part"),
                subpart=chunk.get("subpart"),
                section=chunk.get("section"),
                amm_gm_type=chunk.get("amm_gm_type"),
            )
            db.add(db_chunk)

            if (i + 1) % 100 == 0:
                print(f"  Stored {i + 1}/{len(chunks)} chunks...")

        await db.commit()

        # Update tsvector for full-text search
        await db.execute(text(
            "UPDATE regulation_chunks SET search_vector = to_tsvector('english', content) "
            "WHERE regulation_id = :reg_id AND search_vector IS NULL"
        ), {"reg_id": regulation.id})
        await db.commit()

        print(f"\nDone! Regulation '{reg_name}' loaded with {len(chunks)} chunks.")
        print(f"  Regulation ID: {regulation.id}")


async def seed_from_pdf(file_path: str, name: str, short_name: str = None):
    """Load a regulation from a PDF file."""
    from app.utils.pdf_parser import parse_pdf
    from app.rag.chunker import aviation_chunker

    print(f"Parsing PDF: {file_path}")
    parsed = parse_pdf(file_path)
    print(f"  Pages: {parsed.metadata['page_count']}")

    print("Chunking...")
    chunks = aviation_chunker.chunk_document(parsed)
    print(f"  Chunks: {len(chunks)}")

    if not chunks:
        print("ERROR: No content could be extracted from the PDF.")
        return

    print(f"Generating embeddings for {len(chunks)} chunks...")
    texts = [c.content for c in chunks]
    embeddings = await generate_embeddings(texts)

    async with async_session() as db:
        regulation = Regulation(
            name=name,
            short_name=short_name,
        )
        db.add(regulation)
        await db.flush()

        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            db_chunk = RegulationChunk(
                regulation_id=regulation.id,
                content=chunk.content,
                embedding=embedding,
                part=chunk.metadata.part,
                section=chunk.metadata.section,
            )
            db.add(db_chunk)

        await db.commit()

        await db.execute(text(
            "UPDATE regulation_chunks SET search_vector = to_tsvector('english', content) "
            "WHERE regulation_id = :reg_id AND search_vector IS NULL"
        ), {"reg_id": regulation.id})
        await db.commit()

        print(f"\nDone! Regulation '{name}' loaded with {len(chunks)} chunks.")
        print(f"  Regulation ID: {regulation.id}")


async def seed_regulation(file_path: str, name: str, short_name: str = None):
    # Ensure extensions and tables exist
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.execute(text('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"'))
        await conn.run_sync(Base.metadata.create_all)

    ext = file_path.rsplit(".", 1)[-1].lower()
    if ext == "xml":
        await seed_from_xml(file_path, name, short_name)
    elif ext == "pdf":
        await seed_from_pdf(file_path, name, short_name)
    else:
        print(f"ERROR: Unsupported file format '.{ext}'. Use .xml or .pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed EASA regulations into the database")
    parser.add_argument("file", help="Path to regulation file (XML or PDF)")
    parser.add_argument("--name", help="Full regulation name (auto-detected for XML)")
    parser.add_argument("--short-name", help="Short name (e.g., EAR Air OPS)")
    args = parser.parse_args()

    if not args.name and not args.file.endswith(".xml"):
        parser.error("--name is required for PDF files")

    asyncio.run(seed_regulation(args.file, args.name, args.short_name))
