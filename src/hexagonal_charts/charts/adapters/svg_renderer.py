"""A second, independent adapter: renders charts as hand-built SVG.

This adapter shares *zero* code or libraries with ``matplotlib_renderer.py``
- it uses nothing but the standard library. That's deliberate: it's the
proof, not just the claim, that swapping ``ChartRendererPort``'s
implementation requires no change anywhere else in the codebase.

The rendering is intentionally simple (axis-aligned bars/lines over a fixed
canvas) - the point is the architecture, not the graphics quality.
"""
from __future__ import annotations

from xml.sax.saxutils import escape

from hexagonal_charts.charts.domain.errors import ChartRenderingError
from hexagonal_charts.charts.domain.models import (
    ChartRequest,
    ChartResult,
    ChartType,
    RendererBackend,
)
from hexagonal_charts.charts.domain.ports import ChartRendererPort

_WIDTH = 480
_HEIGHT = 320
_MARGIN = 40
_SERIES_COLORS = ("#4361ee", "#f72585", "#4cc9f0", "#7209b7", "#3a0ca3")


class SvgChartRenderer(ChartRendererPort):
    """Renders a :class:`ChartRequest` to an SVG document using only stdlib."""

    def render(self, request: ChartRequest) -> ChartResult:
        try:
            payload = self._build_svg(request).encode("utf-8")
        except Exception as exc:
            raise ChartRenderingError(
                f"Failed to render chart '{request.title}': {exc}"
            ) from exc

        return ChartResult(
            request_title=request.title,
            chart_type=request.chart_type,
            renderer=RendererBackend.SVG,
            series_count=len(request.series),
            content_type="image/svg+xml",
            payload=payload,
        )

    def _build_svg(self, request: ChartRequest) -> str:
        plot_width = _WIDTH - 2 * _MARGIN
        plot_height = _HEIGHT - 2 * _MARGIN
        max_value = max(
            (value for series in request.series for value in series.values),
            default=1.0,
        )
        max_value = max_value or 1.0

        elements = [self._axes(), self._title(request.title)]
        for series_index, series in enumerate(request.series):
            color = _SERIES_COLORS[series_index % len(_SERIES_COLORS)]
            if request.chart_type is ChartType.LINE:
                elements.append(self._line(series.values, max_value, plot_width, plot_height, color))
            else:
                elements.append(
                    self._bars(
                        series.values,
                        max_value,
                        plot_width,
                        plot_height,
                        color,
                        series_index,
                        len(request.series),
                    )
                )

        body = "\n  ".join(elements)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{_WIDTH}" height="{_HEIGHT}" '
            f'viewBox="0 0 {_WIDTH} {_HEIGHT}">\n  {body}\n</svg>\n'
        )

    def _title(self, title: str) -> str:
        return f'<text x="{_WIDTH / 2}" y="20" text-anchor="middle" font-size="16">{escape(title)}</text>'

    def _axes(self) -> str:
        x0, y0 = _MARGIN, _HEIGHT - _MARGIN
        y1 = _MARGIN
        return (
            f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="black" />\n  '
            f'<line x1="{x0}" y1="{y0}" x2="{_WIDTH - _MARGIN}" y2="{y0}" stroke="black" />'
        )

    def _bars(
        self,
        values: tuple[float, ...],
        max_value: float,
        plot_width: int,
        plot_height: int,
        color: str,
        series_index: int,
        series_count: int,
    ) -> str:
        if not values:
            return ""

        slot_width = plot_width / len(values)
        bar_width = slot_width / max(series_count, 1) * 0.8
        offset = series_index * (slot_width / max(series_count, 1))

        bars = []
        for i, value in enumerate(values):
            bar_height = (value / max_value) * plot_height
            x = _MARGIN + i * slot_width + offset
            y = _HEIGHT - _MARGIN - bar_height
            bars.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_width:.1f}" '
                f'height="{bar_height:.1f}" fill="{color}" />'
            )
        return "\n  ".join(bars)

    def _line(
        self, values: tuple[float, ...], max_value: float, plot_width: int, plot_height: int, color: str
    ) -> str:
        if not values:
            return ""

        step = plot_width / max(len(values) - 1, 1)
        points = []
        for i, value in enumerate(values):
            x = _MARGIN + i * step
            y = _HEIGHT - _MARGIN - (value / max_value) * plot_height
            points.append(f"{x:.1f},{y:.1f}")

        return f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="2" />'
