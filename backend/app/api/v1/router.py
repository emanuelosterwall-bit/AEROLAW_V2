from fastapi import APIRouter

from app.api.v1.routes import documents, analysis, chat, regulations, audit

api_v1_router = APIRouter()

api_v1_router.include_router(documents.router, prefix="/documents", tags=["documents"])
api_v1_router.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
api_v1_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_v1_router.include_router(regulations.router, prefix="/regulations", tags=["regulations"])
api_v1_router.include_router(audit.router, prefix="/audit", tags=["audit"])
