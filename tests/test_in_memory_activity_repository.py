"""Contract test for the in-memory reports adapter."""
from __future__ import annotations

from datetime import datetime, timezone

from hexagonal_charts.reports.adapters.in_memory_repository import InMemoryActivityRepository
from hexagonal_charts.reports.domain.models import ActivityRecord


def _record(subject: str) -> ActivityRecord:
    return ActivityRecord(
        subject=subject, category="test", detail="", occurred_at=datetime.now(timezone.utc)
    )


def test_list_recent_returns_most_recently_added_first() -> None:
    repository = InMemoryActivityRepository()
    repository.add(_record("first"))
    repository.add(_record("second"))

    results = repository.list_recent(limit=10)

    assert [record.subject for record in results] == ["second", "first"]


def test_list_recent_respects_limit() -> None:
    repository = InMemoryActivityRepository()
    for i in range(5):
        repository.add(_record(str(i)))

    assert len(repository.list_recent(limit=2)) == 2
