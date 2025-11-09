from __future__ import annotations

from typing import Optional
from uuid import uuid4

from app.domain.entities import TranscriptAnalysis
from app.ports.repository import TranscriptAnalysisRepository


class InMemoryTranscriptRepository(TranscriptAnalysisRepository):

    def __init__(self) -> None:
        self._store: dict[str, TranscriptAnalysis] = {}

    async def create(self, summary: str, action_items: list[str]) -> TranscriptAnalysis:
        """Create and persist a new `TranscriptAnalysis` entity."""
        entity = TranscriptAnalysis(
            id=str(uuid4()), summary=summary, action_items=action_items
        )
        self._store[entity.id] = entity
        return entity

    async def save(self, entity: TranscriptAnalysis) -> None:
        """Insert or update an existing `TranscriptAnalysis` entity."""
        self._store[entity.id] = entity

    async def get(self, analysis_id: str) -> Optional[TranscriptAnalysis]:
        """Retrieve an entity by ID, or `None` if not found."""
        return self._store.get(analysis_id)

    async def save_many(self, entities: list[TranscriptAnalysis]) -> None:
        """Persist multiple entities in a single pass."""
        for e in entities:
            self._store[e.id] = e

    async def create_many(
        self, items: list[tuple[str, list[str]]]
    ) -> list[TranscriptAnalysis]:
        """Create multiple entities from (summary, action_items) tuples."""
        results: list[TranscriptAnalysis] = []
        for summary, action_items in items:
            entity = TranscriptAnalysis(
                id=str(uuid4()), summary=summary, action_items=action_items
            )
            self._store[entity.id] = entity
            results.append(entity)
        return results
