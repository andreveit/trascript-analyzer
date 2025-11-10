from __future__ import annotations

import pytest

from app.adapters.repositories.memory import InMemoryTranscriptRepository


pytestmark = pytest.mark.asyncio


async def test_create_and_get():
    repo = InMemoryTranscriptRepository()
    created = await repo.create("sum", ["a"])
    fetched = await repo.get(created.id)
    assert fetched == created


async def test_save_and_get():
    repo = InMemoryTranscriptRepository()
    created = await repo.create("sum", ["a"])
    created.summary = "updated"
    await repo.save(created)
    fetched = await repo.get(created.id)
    assert fetched.summary == "updated"


async def test_save_many():
    repo = InMemoryTranscriptRepository()
    e1 = await repo.create("s1", ["a1"])
    e2 = await repo.create("s2", ["a2"])
    e1.summary = "u1"
    e2.summary = "u2"
    await repo.save_many([e1, e2])
    f1 = await repo.get(e1.id)
    f2 = await repo.get(e2.id)
    assert f1.summary == "u1"
    assert f2.summary == "u2"


async def test_create_many():
    repo = InMemoryTranscriptRepository()
    items = await repo.create_many([(f"s{i}", [f"a{i}"]) for i in range(3)])
    assert len(items) == 3
    for e in items:
        assert (await repo.get(e.id)) is not None
