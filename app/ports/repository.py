from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable, Optional

from app.domain.entities import TranscriptAnalysis


class TranscriptAnalysisRepository(ABC):
    @abstractmethod
    async def get(self, analysis_id: str) -> Optional[TranscriptAnalysis]: ...

    @abstractmethod
    async def save(self, entity: TranscriptAnalysis) -> None: ...

    @abstractmethod
    async def save_many(self, entities: list[TranscriptAnalysis]) -> None: ...

    @abstractmethod
    async def create(
        self, summary: str, action_items: list[str]
    ) -> TranscriptAnalysis: ...

    @abstractmethod
    async def create_many(
        self, items: Iterable[tuple[str, list[str]]]
    ) -> list[TranscriptAnalysis]: ...
