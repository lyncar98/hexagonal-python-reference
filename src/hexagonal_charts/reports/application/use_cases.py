"""Use cases for recording and listing activity.

Note that ``RecordActivityUseCase`` accepts plain primitives, not a charts
``ChartResult``. The entrypoint layer does that translation, which is what
lets this domain remain ignorant of the charts domain's existence.
"""
from __future__ import annotations

from datetime import datetime, timezone

from hexagonal_charts.reports.domain.errors import InvalidActivityQueryError
from hexagonal_charts.reports.domain.models import ActivityRecord
from hexagonal_charts.reports.domain.ports import ActivityRepositoryPort


class RecordActivityUseCase:
    def __init__(self, repository: ActivityRepositoryPort) -> None:
        self._repository = repository

    def execute(self, *, subject: str, category: str, detail: str) -> ActivityRecord:
        record = ActivityRecord(
            subject=subject,
            category=category,
            detail=detail,
            occurred_at=datetime.now(timezone.utc),
        )
        self._repository.add(record)
        return record


class ListRecentActivityUseCase:
    def __init__(self, repository: ActivityRepositoryPort) -> None:
        self._repository = repository

    def execute(self, *, limit: int) -> list[ActivityRecord]:
        if limit <= 0:
            raise InvalidActivityQueryError("limit must be a positive integer.")

        return self._repository.list_recent(limit)
