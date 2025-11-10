from contextlib import contextmanager
from fastapi.testclient import TestClient

from app.main import app
from app.api.deps import get_llm, get_repository
from app.adapters.repositories.memory import InMemoryTranscriptRepository
from tests.fakes import FakeLLM
from app.domain.dto import AnalysisDTO


@contextmanager
def _prepare_client():
    shared_repo = InMemoryTranscriptRepository()
    app.dependency_overrides[get_llm] = lambda: FakeLLM()
    app.dependency_overrides[get_repository] = lambda: shared_repo
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.clear()


def test_analyze_success():
    with _prepare_client() as client:
        resp = client.get("/analyses/analyze", params={"transcript": "hello"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"]
        assert data["summary"] == "ok"
        assert data["action_items"] == ["a1", "a2"]


def test_analyze_invalid_returns_400():
    with _prepare_client() as client:
        resp = client.get("/analyses/analyze", params={"transcript": "  "})
        assert resp.status_code == 400
        assert "detail" in resp.json()


def test_get_analysis_roundtrip():
    with _prepare_client() as client:
        created = client.get("/analyses/analyze", params={"transcript": "hello"}).json()
        resp = client.get(f"/analyses/{created['id']}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == created["id"]
        assert data["summary"] == "ok"


def test_analyze_batch_success():
    with _prepare_client() as client:
        payload = {"transcripts": ["t1", "t2", "t3"]}
        resp = client.post("/analyses/analyze/batch", json=payload)
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["items"]) == 3
        assert all(item["summary"] == "ok" for item in data["items"])


def test_llm_error_maps_to_502():
    class FakeLLMError:
        async def run_completion_async(
            self,
            system_prompt: str,
            user_prompt: str,
            dto: type[AnalysisDTO],
        ) -> AnalysisDTO:
            raise RuntimeError("boom")

    with TestClient(app) as client:
        app.state.llm = FakeLLMError()
        app.state.repository = InMemoryTranscriptRepository()
        resp = client.get("/analyses/analyze", params={"transcript": "hello"})
        assert resp.status_code == 502
        assert "detail" in resp.json()
