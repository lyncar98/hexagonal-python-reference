"""An adapter that renders charts with matplotlib, entirely in memory.

This is one of two implementations of :class:`ChartRendererPort` in this
repo (see ``svg_renderer.py`` for the other). Neither the use case nor the
API route has any knowledge of matplotlib.
"""
from __future__ import annotations

import io

import matplotlib

matplotlib.use("Agg")  # headless: no display server required

import matplotlib.pyplot as plt

from hexagonal_charts.charts.domain.errors import ChartRenderingError
from hexagonal_charts.charts.domain.models import (
    ChartRequest,
    ChartResult,
    ChartType,
    RendererBackend,
)
from hexagonal_charts.charts.domain.ports import ChartRendererPort


class MatplotlibChartRenderer(ChartRendererPort):
    """Renders a :class:`ChartRequest` to a PNG image using matplotlib."""

    def render(self, request: ChartRequest) -> ChartResult:
        try:
            figure, axes = plt.subplots()
            try:
                for series in request.series:
                    if request.chart_type is ChartType.LINE:
                        axes.plot(request.x_labels, series.values, label=series.name)
                    else:
                        axes.bar(request.x_labels, series.values, label=series.name)

                axes.set_title(request.title)
                if len(request.series) > 1:
                    axes.legend()

                buffer = io.BytesIO()
                figure.savefig(buffer, format="png")
            finally:
                plt.close(figure)
        except Exception as exc:
            raise ChartRenderingError(
                f"Failed to render chart '{request.title}': {exc}"
            ) from exc

        return ChartResult(
            request_title=request.title,
            chart_type=request.chart_type,
            renderer=RendererBackend.MATPLOTLIB,
            series_count=len(request.series),
            content_type="image/png",
            payload=buffer.getvalue(),
        )
