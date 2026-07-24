"""Contract tests for the SVG adapter.

Same contract as ``test_matplotlib_renderer.py`` - this is the point: two
completely independent implementations, checked against the same
behavioral expectations.
"""
from __future__ import annotations

from unittest.mock import patch

import pytest

from hexagonal_charts.charts.adapters.svg_renderer import SvgChartRenderer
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
def test_render_produces_a_valid_svg_payload(chart_type: ChartType) -> None:
    renderer = SvgChartRenderer()

    result = renderer.render(_request(chart_type))

    assert result.request_title == "Signups by Week"
    assert result.renderer is RendererBackend.SVG
    assert result.series_count == 2
    assert result.content_type == "image/svg+xml"

    svg_text = result.payload.decode("utf-8")
    assert svg_text.startswith("<svg")
    assert svg_text.strip().endswith("</svg>")
    assert "Signups by Week" in svg_text


def test_render_escapes_untrusted_title_text() -> None:
    renderer = SvgChartRenderer()
    request = ChartRequest(
        title="<script>alert(1)</script>",
        chart_type=ChartType.BAR,
        x_labels=("A",),
        series=(DataSeries(name="s", values=(1.0,)),),
    )

    result = renderer.render(request)

    svg_text = result.payload.decode("utf-8")
    assert "<script>" not in svg_text
    assert "&lt;script&gt;" in svg_text


def test_render_handles_an_empty_series_without_dividing_by_zero() -> None:
    renderer = SvgChartRenderer()
    request = ChartRequest(
        title="Empty",
        chart_type=ChartType.BAR,
        x_labels=(),
        series=(DataSeries(name="s", values=()),),
    )

    result = renderer.render(request)

    assert result.payload.decode("utf-8").startswith("<svg")


def test_render_wraps_underlying_failures_as_domain_error() -> None:
    renderer = SvgChartRenderer()

    with (
        patch.object(SvgChartRenderer, "_build_svg", side_effect=RuntimeError("boom")),
        pytest.raises(ChartRenderingError, match="Signups by Week"),
    ):
        renderer.render(_request())
