from __future__ import annotations

from typing import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.application.services.analyzer_service import AnalyzerService
from tests.fakes import FakeLLM, FakeLLMErroring, FakeRepo


@pytest.fixture()
def fake_llm() -> FakeLLM:
    return FakeLLM()


@pytest.fixture()
def fake_llm_erroring() -> FakeLLMErroring:
    return FakeLLMErroring()


@pytest.fixture()
def fake_llm_slow() -> FakeLLM:
    # Short delay; tune with service timeout in tests
    return FakeLLM(delay=0.2)


@pytest.fixture()
def fake_repo() -> FakeRepo:
    return FakeRepo()


@pytest.fixture()
def service(fake_llm: FakeLLM, fake_repo: FakeRepo) -> AnalyzerService:
    return AnalyzerService(
        llm=fake_llm,
        repository=fake_repo,
        max_concurrency=5,
        llm_timeout=0.5,
    )


@pytest.fixture()
def app_client(fake_llm: FakeLLM, fake_repo: FakeRepo) -> Iterator[TestClient]:
    """Test client with app.state dependencies swapped to fakes.

    Uses lifespan from app.main but replaces runtime state before requests.
    """
    with TestClient(app) as client:
        app.state.llm = fake_llm
        app.state.repository = fake_repo
        yield client
