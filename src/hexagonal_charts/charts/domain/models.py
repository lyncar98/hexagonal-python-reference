"""Domain models for the charts vertical slice.

These are plain, framework-free data structures. They are the vocabulary
that the application layer and every adapter agree to speak.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class ChartType(str, Enum):
    BAR = "bar"
    LINE = "line"


class RendererBackend(str, Enum):
    """Which adapter should satisfy the ``ChartRendererPort`` for this request.

    This enum lives in the domain because *choosing a rendering strategy* is
    a legitimate part of the request - but the domain never imports the
    adapters that implement each backend; the composition root does that.
    """

    MATPLOTLIB = "matplotlib"
    SVG = "svg"


@dataclass(frozen=True, slots=True)
class DataSeries:
    """A single named sequence of numeric values."""

    name: str
    values: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class ChartRequest:
    """Everything needed to render a chart, and nothing else.

    Deliberately has no notion of a user, a tenant, or a storage location -
    those are adapter or application concerns, not domain concerns.
    """

    title: str
    chart_type: ChartType
    x_labels: tuple[str, ...]
    series: tuple[DataSeries, ...] = field(default_factory=tuple)
    renderer: RendererBackend = RendererBackend.MATPLOTLIB


@dataclass(frozen=True, slots=True)
class ChartResult:
    """The outcome of rendering a chart, independent of storage medium."""

    request_title: str
    chart_type: ChartType
    renderer: RendererBackend
    series_count: int
    content_type: str
    payload: bytes
