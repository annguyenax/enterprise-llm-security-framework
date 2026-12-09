"""FastAPI application entrypoint — LLM Security Gateway academic PoC.

Lab-scale proof-of-concept for a university internship project. NOT
production-ready (see AGENT_RULES.md rule 8 and docs/decisions/ADR-001-mvp-scope.md).
SQLite FTS5/BM25 retrieval and the guarded `/v1/rag/query` path are
implemented. No external LLM is called; the provider remains a local mock.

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
        "Lab-scale proof-of-concept guardrail gateway for a university internship project. "
        "Not production-ready. Uses SQLite FTS5/BM25 retrieval plus embeddings, rule-based guards "
        "and an optional local semantic judge. The default provider is a deterministic mock, so "
        "no external LLM is called unless local Ollama or an approved cloud provider is configured."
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
