from __future__ import annotations

import pytest

from app.application.exceptions import (
    AnalysisNotFoundError,
    InvalidTranscriptError,
    LLMServiceError,
)
from app.application.services.analyzer_service import AnalyzerService


pytestmark = pytest.mark.asyncio


async def test_analyze_success(service: AnalyzerService):
    entity = await service.analyze("hello world")
    assert entity.id
    assert entity.summary == "ok"
    assert entity.action_items == ["a1", "a2"]


async def test_analyze_invalid_transcript(service: AnalyzerService):
    with pytest.raises(InvalidTranscriptError):
        await service.analyze("   ")


async def test_get_by_id_found(service: AnalyzerService):
    created = await service.analyze("hello")
    fetched = await service.get_by_id(created.id)
    assert fetched == created


async def test_get_by_id_not_found(service: AnalyzerService):
    with pytest.raises(AnalysisNotFoundError):
        await service.get_by_id("does-not-exist")


async def test_analyze_batch_success(service: AnalyzerService):
    items = await service.analyze_batch(["t1", "t2", "t3"])
    assert len(items) == 3
    assert all(e.summary == "ok" for e in items)
    ids = [e.id for e in items]
    assert len(ids) == len(set(ids))


async def test_analyze_batch_invalid_empty(service: AnalyzerService):
    with pytest.raises(InvalidTranscriptError):
        await service.analyze_batch([])


async def test_analyze_batch_invalid_blank_item(service: AnalyzerService):
    with pytest.raises(InvalidTranscriptError):
        await service.analyze_batch(["valid", " "])


async def test_analyze_batch_failure_llm(fake_llm_erroring, fake_repo):
    svc = AnalyzerService(
        llm=fake_llm_erroring,
        repository=fake_repo,
        max_concurrency=2,
        llm_timeout=0.5,
    )
    with pytest.raises(LLMServiceError):
        await svc.analyze_batch(["a", "b"])


async def test_timeout_path(fake_llm_slow, fake_repo):
    svc = AnalyzerService(
        llm=fake_llm_slow,
        repository=fake_repo,
        max_concurrency=1,
        llm_timeout=0.05,
    )
    with pytest.raises(LLMServiceError):
        await svc.analyze("this will timeout")

