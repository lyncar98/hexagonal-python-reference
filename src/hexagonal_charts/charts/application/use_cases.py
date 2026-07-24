"""Use cases: the application-specific orchestration of domain logic.

A use case validates input against domain rules and delegates the actual
work to whatever port implementation it was given. It has no idea which
adapter is behind that port.
"""
from __future__ import annotations

from hexagonal_charts.charts.domain.errors import InvalidChartRequestError
from hexagonal_charts.charts.domain.models import ChartRequest, ChartResult
from hexagonal_charts.charts.domain.ports import ChartRendererPort


class RenderChartUseCase:
    """Validates a chart request and renders it via an injected port.

    Note that this same class is reused with *two different* renderer
    instances (see the composition root) - the use case has no notion of
    "which backend"; that choice is made entirely outside this class.
    """

    def __init__(self, renderer: ChartRendererPort) -> None:
        self._renderer = renderer

    def execute(self, request: ChartRequest) -> ChartResult:
        self._validate(request)
        return self._renderer.render(request)

    @staticmethod
    def _validate(request: ChartRequest) -> None:
        if not request.title.strip():
            raise InvalidChartRequestError("A chart must have a non-empty title.")

        if not request.series:
            raise InvalidChartRequestError("A chart must have at least one data series.")

        expected_length = len(request.x_labels)
        for series in request.series:
            if len(series.values) != expected_length:
                raise InvalidChartRequestError(
                    f"Series '{series.name}' has {len(series.values)} value(s) but "
                    f"there are {expected_length} label(s); they must match."
                )
