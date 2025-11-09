from __future__ import annotations

from fastapi import FastAPI

from app.adapters.openai import OpenAIAdapter
from app.adapters.repositories.memory import InMemoryTranscriptRepository
from app.api import routes
from app.api.error import register_error_handlers
from app.application.services.analyzer_service import AnalyzerService
from app.configurations import EnvConfigs


app = FastAPI(title="Transcript Analyzer API", version="1.0.0")

env = EnvConfigs()
llm = OpenAIAdapter(api_key=env.OPENAI_API_KEY, model=env.OPENAI_MODEL)
repo = InMemoryTranscriptRepository()
service = AnalyzerService(
    llm=llm,
    repository=repo,
    max_concurrency=env.MAX_BATCH_CONCURRENCY,
    llm_timeout=env.LLM_TIMEOUT_SECONDS,
)

def _service_dep() -> AnalyzerService:
    return service

app.dependency_overrides[AnalyzerService] = _service_dep

app.include_router(routes.router)

register_error_handlers(app)
