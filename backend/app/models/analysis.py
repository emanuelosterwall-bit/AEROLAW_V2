import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.database import Base


class ComplianceAnalysis(Base):
    __tablename__ = "compliance_analyses"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("documents.id"))
    status: Mapped[str] = mapped_column(String(20), default="running")
    chapter_key: Mapped[str | None] = mapped_column(String(300))
    overall_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    summary: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    gaps: Mapped[list["GapItem"]] = relationship(back_populates="analysis", cascade="all, delete-orphan")


class GapItem(Base):
    __tablename__ = "gap_items"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    analysis_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("compliance_analyses.id", ondelete="CASCADE"))
    document_section: Mapped[str | None] = mapped_column(String(500))
    regulation_reference: Mapped[str | None] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(30))
    risk_level: Mapped[str] = mapped_column(String(10))
    gap_description: Mapped[str | None] = mapped_column(Text)
    recommendation: Mapped[str | None] = mapped_column(Text)
    chapter_group: Mapped[str | None] = mapped_column(String(300))
    document_chunk_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("document_chunks.id"))
    regulation_chunk_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("regulation_chunks.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    analysis: Mapped["ComplianceAnalysis"] = relationship(back_populates="gaps")
