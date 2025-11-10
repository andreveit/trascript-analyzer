from __future__ import annotations

import asyncio
from typing import Any

from app.domain.dto import AnalysisDTO
from app.adapters.repositories.memory import InMemoryTranscriptRepository


class FakeLLM:
    """A simple fake LLM that returns a predetermined DTO.

    Optionally sleeps for `delay` seconds before returning.
    """

    def __init__(self, summary: str = "ok", items: list[str] | None = None, delay: float = 0.0) -> None:
        self._summary = summary
        self._items = items or ["a1", "a2"]
        self._delay = delay

    async def run_completion_async(self, system_prompt: str, user_prompt: str, dto: type[AnalysisDTO]) -> AnalysisDTO:  # noqa: ARG002
        if self._delay:
            await asyncio.sleep(self._delay)
        return dto(summary=self._summary, action_items=list(self._items))

    def run_completion(self, system_prompt: str, user_prompt: str, dto: type[AnalysisDTO]) -> AnalysisDTO:  # noqa: ARG002
        return dto(summary=self._summary, action_items=list(self._items))


class FakeLLMErroring(FakeLLM):
    async def run_completion_async(self, system_prompt: str, user_prompt: str, dto: type[AnalysisDTO]) -> AnalysisDTO:  # noqa: ARG002
        raise RuntimeError("simulated llm failure")


class FakeRepo(InMemoryTranscriptRepository):
    """Alias over in-memory repo for clarity and isolation per-test."""
    pass

