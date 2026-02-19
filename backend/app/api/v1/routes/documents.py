import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.models.document import DocumentChunk
from app.schemas.document import DocumentResponse, DocumentListResponse, ChapterInfo, ChapterListResponse
from app.services.document_service import document_service
from app.workers.ingestion import process_document
from app.rag.chain import group_chunks_by_chapter

router = APIRouter()


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ("pdf", "docx"):
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")

    doc = await document_service.upload(file, db)
    background_tasks.add_task(process_document, doc.id)
    return doc


@router.get("", response_model=DocumentListResponse)
async def list_documents(db: AsyncSession = Depends(get_db)):
    docs, total = await document_service.list_documents(db)
    return DocumentListResponse(documents=docs, total=total)


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    doc = await document_service.get_document(document_id, db)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.get("/{document_id}/chapters", response_model=ChapterListResponse)
async def get_document_chapters(document_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    doc = await document_service.get_document(document_id, db)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.status != "ready":
        raise HTTPException(status_code=400, detail="Document is not ready")

    result = await db.execute(
        select(DocumentChunk)
        .where(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.chunk_index)
    )
    chunks = list(result.scalars().all())
    chapter_groups = group_chunks_by_chapter(chunks)

    chapters = [
        ChapterInfo(
            key=g.key,
            title=g.title,
            chunk_count=len(g.chunks),
            estimated_tokens=g.estimated_tokens,
        )
        for g in chapter_groups
    ]
    return ChapterListResponse(
        document_id=document_id,
        chapters=chapters,
        total=len(chapters),
    )


@router.delete("/{document_id}")
async def delete_document(document_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    deleted = await document_service.delete_document(document_id, db)
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"detail": "Document deleted"}
