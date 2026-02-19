from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text

from app.config import settings
from app.api.v1.router import api_v1_router
from app.models.database import engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\""))
        await conn.run_sync(Base.metadata.create_all)
        # Add new columns to existing databases
        await conn.execute(text(
            "ALTER TABLE gap_items ADD COLUMN IF NOT EXISTS chapter_group VARCHAR(300)"
        ))
        await conn.execute(text(
            "ALTER TABLE compliance_analyses ADD COLUMN IF NOT EXISTS chapter_key VARCHAR(300)"
        ))
    yield
    await engine.dispose()


app = FastAPI(
    title="AeroLaw API",
    description="Aviation Legal Intelligence Workspace",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_v1_router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {"status": "ok"}
