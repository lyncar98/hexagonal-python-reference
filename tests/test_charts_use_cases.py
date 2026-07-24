"""Unit tests for the charts application layer, using a fake port.

No matplotlib, no FastAPI, no filesystem - this is the fast, deterministic
layer of the test pyramid.
"""
from __future__ import annotations

import pytest

from hexagonal_charts.charts.application.use_cases import RenderChartUseCase
from hexagonal_charts.charts.domain.errors import ChartRenderingError, InvalidChartRequestError
from hexagonal_charts.charts.domain.models import ChartRequest, ChartType, DataSeries
from tests.fakes import FakeChartRenderer


def _valid_request(**overrides: object) -> ChartRequest:
    defaults: dict[str, object] = {
        "title": "Quarterly Revenue",
        "chart_type": ChartType.BAR,
        "x_labels": ("Q1", "Q2", "Q3"),
        "series": (DataSeries(name="Revenue", values=(10.0, 20.0, 30.0)),),
    }
    defaults.update(overrides)
    return ChartRequest(**defaults)  # type: ignore[arg-type]


def test_execute_delegates_to_the_configured_renderer() -> None:
    renderer = FakeChartRenderer()
    use_case = RenderChartUseCase(renderer=renderer)
    request = _valid_request()

    result = use_case.execute(request)

    assert renderer.received_requests == [request]
    assert result.request_title == "Quarterly Revenue"
    assert result.payload == b"fake-chart-bytes"


def test_execute_rejects_blank_title() -> None:
    use_case = RenderChartUseCase(renderer=FakeChartRenderer())

    with pytest.raises(InvalidChartRequestError):
        use_case.execute(_valid_request(title="   "))


def test_execute_rejects_request_with_no_series() -> None:
    use_case = RenderChartUseCase(renderer=FakeChartRenderer())

    with pytest.raises(InvalidChartRequestError):
        use_case.execute(_valid_request(series=()))


def test_execute_rejects_mismatched_series_length() -> None:
    use_case = RenderChartUseCase(renderer=FakeChartRenderer())
    request = _valid_request(series=(DataSeries(name="Revenue", values=(1.0, 2.0)),))

    with pytest.raises(InvalidChartRequestError, match="Revenue"):
        use_case.execute(request)


def test_execute_propagates_rendering_failures() -> None:
    use_case = RenderChartUseCase(renderer=FakeChartRenderer(fail=True))

    with pytest.raises(ChartRenderingError):
        use_case.execute(_valid_request())


def test_validation_runs_before_the_renderer_is_invoked() -> None:
    renderer = FakeChartRenderer()
    use_case = RenderChartUseCase(renderer=renderer)

    with pytest.raises(InvalidChartRequestError):
        use_case.execute(_valid_request(series=()))

    assert renderer.received_requests == []
