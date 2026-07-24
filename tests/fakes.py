"""Test doubles used to exercise the application layers in isolation."""
from __future__ import annotations

from hexagonal_charts.charts.domain.errors import ChartRenderingError
from hexagonal_charts.charts.domain.models import ChartRequest, ChartResult, RendererBackend
from hexagonal_charts.charts.domain.ports import ChartRendererPort
from hexagonal_charts.reports.domain.models import ActivityRecord
from hexagonal_charts.reports.domain.ports import ActivityRepositoryPort


class FakeChartRenderer(ChartRendererPort):
    """An in-memory renderer port with no third-party dependencies.

    Used to prove that the charts application layer only depends on the
    ``ChartRendererPort`` abstraction, not on matplotlib or the SVG adapter.
    """

    def __init__(self, *, fail: bool = False) -> None:
        self.fail = fail
        self.received_requests: list[ChartRequest] = []

    def render(self, request: ChartRequest) -> ChartResult:
        self.received_requests.append(request)
        if self.fail:
            raise ChartRenderingError("fake renderer configured to fail")

        return ChartResult(
            request_title=request.title,
            chart_type=request.chart_type,
            renderer=RendererBackend.MATPLOTLIB,
            series_count=len(request.series),
            content_type="image/x-fake",
            payload=b"fake-chart-bytes",
        )


class FakeActivityRepository(ActivityRepositoryPort):
    """An in-memory activity repository double, for testing the reports use cases."""

    def __init__(self) -> None:
        self.records: list[ActivityRecord] = []

    def add(self, record: ActivityRecord) -> None:
        self.records.append(record)

    def list_recent(self, limit: int) -> list[ActivityRecord]:
        return list(reversed(self.records))[:limit]
