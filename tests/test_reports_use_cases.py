"""Unit tests for the reports application layer, using a fake repository."""
from __future__ import annotations

import pytest

from hexagonal_charts.reports.application.use_cases import (
    ListRecentActivityUseCase,
    RecordActivityUseCase,
)
from hexagonal_charts.reports.domain.errors import InvalidActivityQueryError
from tests.fakes import FakeActivityRepository


def test_record_activity_persists_and_returns_a_record() -> None:
    repository = FakeActivityRepository()
    use_case = RecordActivityUseCase(repository=repository)

    record = use_case.execute(subject="Q1 Revenue", category="chart_rendered", detail="svg")

    assert repository.records == [record]
    assert record.subject == "Q1 Revenue"
    assert record.category == "chart_rendered"


def test_list_recent_activity_returns_most_recent_first() -> None:
    repository = FakeActivityRepository()
    record_use_case = RecordActivityUseCase(repository=repository)
    list_use_case = ListRecentActivityUseCase(repository=repository)

    first = record_use_case.execute(subject="First", category="chart_rendered", detail="a")
    second = record_use_case.execute(subject="Second", category="chart_rendered", detail="b")

    results = list_use_case.execute(limit=10)

    assert results == [second, first]


def test_list_recent_activity_respects_limit() -> None:
    repository = FakeActivityRepository()
    record_use_case = RecordActivityUseCase(repository=repository)
    list_use_case = ListRecentActivityUseCase(repository=repository)

    for i in range(5):
        record_use_case.execute(subject=f"Chart {i}", category="chart_rendered", detail="")

    results = list_use_case.execute(limit=2)

    assert len(results) == 2


def test_list_recent_activity_rejects_non_positive_limit() -> None:
    use_case = ListRecentActivityUseCase(repository=FakeActivityRepository())

    with pytest.raises(InvalidActivityQueryError):
        use_case.execute(limit=0)
