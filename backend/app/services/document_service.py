import os
import uuid
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.document import Document


class DocumentService:
    async def upload(self, file: UploadFile, db: AsyncSession) -> Document:
        upload_dir = Path(settings.upload_dir)
        upload_dir.mkdir(parents=True, exist_ok=True)

        ext = Path(file.filename).suffix
        stored_name = f"{uuid.uuid4()}{ext}"
        file_path = upload_dir / stored_name

        content = await file.read()
        file_path.write_bytes(content)

        doc = Document(
            filename=stored_name,
            original_name=file.filename,
            file_type=ext.lstrip("."),
            file_size_bytes=len(content),
            status="processing",
        )
        db.add(doc)
        await db.commit()
        await db.refresh(doc)
        return doc

    async def list_documents(self, db: AsyncSession) -> tuple[list[Document], int]:
        result = await db.execute(
            select(Document).order_by(Document.created_at.desc())
        )
        docs = list(result.scalars().all())
        count_result = await db.execute(select(func.count(Document.id)))
        total = count_result.scalar()
        return docs, total

    async def get_document(self, doc_id: uuid.UUID, db: AsyncSession) -> Document | None:
        result = await db.execute(select(Document).where(Document.id == doc_id))
        return result.scalar_one_or_none()

    async def delete_document(self, doc_id: uuid.UUID, db: AsyncSession) -> bool:
        doc = await self.get_document(doc_id, db)
        if not doc:
            return False

        file_path = Path(settings.upload_dir) / doc.filename
        if file_path.exists():
            os.remove(file_path)

        await db.delete(doc)
        await db.commit()
        return True


document_service = DocumentService()
