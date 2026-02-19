import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.schemas.analysis import AnalysisCreate, AnalysisResponse, AnalysisListResponse
from app.services.analysis_service import analysis_service
from app.services.document_service import document_service
from app.workers.ingestion import run_compliance_analysis

router = APIRouter()


@router.post("", response_model=AnalysisResponse)
async def create_analysis(
    body: AnalysisCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    doc = await document_service.get_document(body.document_id, db)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.status != "ready":
        raise HTTPException(status_code=400, detail="Document is not ready for analysis")

    analysis = await analysis_service.create_analysis(body.document_id, db, chapter_key=body.chapter_key)
    background_tasks.add_task(run_compliance_analysis, analysis.id, body.chapter_key)
    return analysis


@router.get("", response_model=AnalysisListResponse)
async def list_analyses(db: AsyncSession = Depends(get_db)):
    analyses, total = await analysis_service.list_analyses(db)
    return AnalysisListResponse(analyses=analyses, total=total)


@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(analysis_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    analysis = await analysis_service.get_analysis(analysis_id, db)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis


@router.delete("/{analysis_id}")
async def delete_analysis(analysis_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    deleted = await analysis_service.delete_analysis(analysis_id, db)
    if not deleted:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return {"detail": "Analysis deleted"}


@router.delete("")
async def delete_all_analyses(db: AsyncSession = Depends(get_db)):
    count = await analysis_service.delete_all_analyses(db)
    return {"detail": f"Deleted {count} analyses"}
