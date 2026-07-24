"""Contract tests for the matplotlib adapter.

These validate that the adapter honors the ``ChartRendererPort`` contract
(returns a well-formed ``ChartResult``, raises the domain error on failure)
without asserting anything about exact pixel content, which would be
brittle across matplotlib versions and fonts.
"""
from __future__ import annotations

from unittest.mock import patch

import pytest

from hexagonal_charts.charts.adapters.matplotlib_renderer import MatplotlibChartRenderer
from hexagonal_charts.charts.domain.errors import ChartRenderingError
from hexagonal_charts.charts.domain.models import (
    ChartRequest,
    ChartType,
    DataSeries,
    RendererBackend,
)


def _request(chart_type: ChartType = ChartType.BAR) -> ChartRequest:
    return ChartRequest(
        title="Signups by Week",
        chart_type=chart_type,
        x_labels=("W1", "W2", "W3"),
        series=(
            DataSeries(name="Trial", values=(5.0, 8.0, 13.0)),
            DataSeries(name="Paid", values=(1.0, 2.0, 4.0)),
        ),
    )


@pytest.mark.parametrize("chart_type", [ChartType.BAR, ChartType.LINE])
def test_render_produces_a_png_payload(chart_type: ChartType) -> None:
    renderer = MatplotlibChartRenderer()

    result = renderer.render(_request(chart_type))

    assert result.request_title == "Signups by Week"
    assert result.renderer is RendererBackend.MATPLOTLIB
    assert result.series_count == 2
    assert result.content_type == "image/png"
    assert result.payload.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(result.payload) > 0


def test_render_wraps_underlying_failures_as_domain_error() -> None:
    renderer = MatplotlibChartRenderer()

    with (
        patch(
            "hexagonal_charts.charts.adapters.matplotlib_renderer.plt.subplots",
            side_effect=RuntimeError("boom"),
        ),
        pytest.raises(ChartRenderingError, match="Signups by Week"),
    ):
        renderer.render(_request())
