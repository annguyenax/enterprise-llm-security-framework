"""FastAPI application entrypoint — Shield AI (LLM Security Gateway).

Multi-layer defense gateway for Text-to-SQL, Agent tool-use, and RAG pipelines:
Input Guard, SQL AST/ACL Guard, Result/RAG Guard, Value-level Taint tracking,
Human Approval Queue, and Output/DLP Guard.

Run locally with:
    uvicorn app.main:app --reload
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI

from app.api.routes import router
from app.api.agent_routes import router as agent_router
from app.api.demo_routes import router as demo_router
from app.api.sql_routes import router as sql_router
from app.core import telemetry
from app.core.config import settings
from app.workspace import store as workspace_store
from app.workspace.routes import router as workspace_router

# Ollama is an explicitly enabled, local-only provider. Importing its module
# registers it through the existing ADR-004 provider seam.
if settings.llm_provider.strip().lower() == "ollama":
    from app.services.providers import ollama as _ollama  # noqa: F401
# Anthropic (Claude) is a paid cloud provider; enabled only explicitly and
# only after maintainer approval (AGENT_RULES rule 4).
if settings.llm_provider.strip().lower() == "anthropic":
    from app.services.providers import anthropic as _anthropic  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Ensure the audit log directory exists before the app starts serving.
    Path(settings.log_path).parent.mkdir(parents=True, exist_ok=True)
    # Workspace rows/files are authoritative. Reconcile them at service
    # startup so bundled/seeded documents and metadata are searchable even
    # when the retrieval database was created later.
    workspace_store.synchronize_document_index()
    yield


app = FastAPI(
    title="LLM Security Gateway",
    description=(
        "Shield AI — Multi-layer guardrail gateway for Text-to-SQL, Agent tool-use, "
        "and RAG pipelines. Not production-ready. Uses SQLite FTS5/BM25 retrieval, "
        "rule-based guards, Value Taint, and a local mock default (no external LLM when unconfigured)."
    ),
    version="0.12.0",
    lifespan=lifespan,
)

telemetry.setup()
telemetry.install_middleware(app)

app.include_router(router)
app.include_router(sql_router)
app.include_router(agent_router)
app.include_router(workspace_router)
app.include_router(demo_router)
