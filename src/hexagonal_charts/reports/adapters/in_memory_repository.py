"""An in-memory implementation of ``ActivityRepositoryPort``.

Deliberately the simplest possible adapter - a list behind a lock - to keep
the demo dependency-free. A real deployment would swap this for a SQL or
document-store adapter without touching the reports domain or application
layers at all.
"""
from __future__ import annotations

import threading

from hexagonal_charts.reports.domain.models import ActivityRecord
from hexagonal_charts.reports.domain.ports import ActivityRepositoryPort


class InMemoryActivityRepository(ActivityRepositoryPort):
    def __init__(self) -> None:
        self._records: list[ActivityRecord] = []
        self._lock = threading.Lock()

    def add(self, record: ActivityRecord) -> None:
        with self._lock:
            self._records.append(record)

    def list_recent(self, limit: int) -> list[ActivityRecord]:
        with self._lock:
            return list(reversed(self._records))[:limit]
