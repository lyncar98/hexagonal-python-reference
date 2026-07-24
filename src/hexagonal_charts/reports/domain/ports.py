"""Ports for the reports domain."""
from __future__ import annotations

from abc import ABC, abstractmethod

from hexagonal_charts.reports.domain.models import ActivityRecord


class ActivityRepositoryPort(ABC):
    """Stores and retrieves activity records.

    This is the same shape as the generic repository pattern used
    throughout a larger hexagonal system: a narrow, domain-defined
    interface that a persistence adapter (in-memory, SQL, or otherwise)
    implements without the domain knowing which one is in use.
    """

    @abstractmethod
    def add(self, record: ActivityRecord) -> None:
        raise NotImplementedError

    @abstractmethod
    def list_recent(self, limit: int) -> list[ActivityRecord]:
        """Return up to ``limit`` records, most recent first."""
        raise NotImplementedError
