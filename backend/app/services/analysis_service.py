import uuid
from datetime import datetime

from sqlalchemy import delete, select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.analysis import ComplianceAnalysis, GapItem


class AnalysisService:
    async def create_analysis(self, document_id: uuid.UUID, db: AsyncSession, chapter_key: str | None = None) -> ComplianceAnalysis:
        analysis = ComplianceAnalysis(
            document_id=document_id,
            status="running",
            chapter_key=chapter_key,
        )
        db.add(analysis)
        await db.commit()
        # Re-fetch with eager-loaded gaps to avoid lazy-load outside async context
        return await self.get_analysis(analysis.id, db)

    async def get_analysis(self, analysis_id: uuid.UUID, db: AsyncSession) -> ComplianceAnalysis | None:
        result = await db.execute(
            select(ComplianceAnalysis)
            .options(selectinload(ComplianceAnalysis.gaps))
            .where(ComplianceAnalysis.id == analysis_id)
        )
        return result.scalar_one_or_none()

    async def list_analyses(self, db: AsyncSession) -> tuple[list[ComplianceAnalysis], int]:
        result = await db.execute(
            select(ComplianceAnalysis)
            .options(selectinload(ComplianceAnalysis.gaps))
            .order_by(ComplianceAnalysis.created_at.desc())
        )
        analyses = list(result.scalars().all())
        count_result = await db.execute(select(func.count(ComplianceAnalysis.id)))
        total = count_result.scalar()
        return analyses, total

    async def complete_analysis(
        self,
        analysis_id: uuid.UUID,
        score: float,
        summary: str,
        gaps: list[dict],
        db: AsyncSession,
    ) -> ComplianceAnalysis:
        analysis = await self.get_analysis(analysis_id, db)
        analysis.status = "completed"
        analysis.overall_score = score
        analysis.summary = summary
        analysis.completed_at = datetime.utcnow()

        for gap_data in gaps:
            gap = GapItem(analysis_id=analysis_id, **gap_data)
            db.add(gap)

        await db.commit()
        await db.refresh(analysis)
        return analysis


    async def delete_analysis(self, analysis_id: uuid.UUID, db: AsyncSession) -> bool:
        analysis = await self.get_analysis(analysis_id, db)
        if not analysis:
            return False
        await db.delete(analysis)
        await db.commit()
        return True

    async def delete_all_analyses(self, db: AsyncSession) -> int:
        count_result = await db.execute(select(func.count(ComplianceAnalysis.id)))
        count = count_result.scalar()
        await db.execute(delete(GapItem))
        await db.execute(delete(ComplianceAnalysis))
        await db.commit()
        return count


analysis_service = AnalysisService()
