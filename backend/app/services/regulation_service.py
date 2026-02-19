import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.regulation import Regulation


class RegulationService:
    async def list_regulations(self, db: AsyncSession) -> tuple[list[Regulation], int]:
        result = await db.execute(
            select(Regulation).order_by(Regulation.name)
        )
        regs = list(result.scalars().all())
        count_result = await db.execute(select(func.count(Regulation.id)))
        total = count_result.scalar()
        return regs, total

    async def get_regulation(self, reg_id: uuid.UUID, db: AsyncSession) -> Regulation | None:
        result = await db.execute(
            select(Regulation).where(Regulation.id == reg_id)
        )
        return result.scalar_one_or_none()

    async def search_regulations(self, query: str, db: AsyncSession) -> list[Regulation]:
        result = await db.execute(
            select(Regulation).where(
                Regulation.name.ilike(f"%{query}%")
            )
        )
        return list(result.scalars().all())


regulation_service = RegulationService()
