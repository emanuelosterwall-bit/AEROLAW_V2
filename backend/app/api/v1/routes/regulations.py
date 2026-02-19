import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.schemas.regulation import RegulationResponse, RegulationListResponse
from app.services.regulation_service import regulation_service

router = APIRouter()


@router.get("", response_model=RegulationListResponse)
async def list_regulations(db: AsyncSession = Depends(get_db)):
    regs, total = await regulation_service.list_regulations(db)
    return RegulationListResponse(regulations=regs, total=total)


@router.get("/search", response_model=list[RegulationResponse])
async def search_regulations(q: str, db: AsyncSession = Depends(get_db)):
    return await regulation_service.search_regulations(q, db)


@router.get("/{regulation_id}", response_model=RegulationResponse)
async def get_regulation(regulation_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    reg = await regulation_service.get_regulation(regulation_id, db)
    if not reg:
        raise HTTPException(status_code=404, detail="Regulation not found")
    return reg
