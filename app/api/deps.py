from typing import Annotated

from fastapi import Depends, Request

from app.adapters.repositories.memory import InMemoryTranscriptRepository
from app.application.services.analyzer_service import AnalyzerService
from app.configurations import EnvConfigs
from app.ports.llm import LLm


def get_settings(request: Request) -> EnvConfigs:
    return request.app.state.settings


def get_llm(request: Request) -> LLm:
    return request.app.state.llm


def get_repository(request: Request) -> InMemoryTranscriptRepository:
    return request.app.state.repository


def get_service(
    llm: Annotated[LLm, Depends(get_llm)],
    repo: Annotated[InMemoryTranscriptRepository, Depends(get_repository)],
    settings: Annotated[EnvConfigs, Depends(get_settings)],
) -> AnalyzerService:
    return AnalyzerService(
        llm=llm,
        repository=repo,
        max_concurrency=settings.MAX_BATCH_CONCURRENCY,
        llm_timeout=settings.LLM_TIMEOUT_SECONDS,
    )
