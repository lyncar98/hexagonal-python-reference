"""Ports: the boundary the charts domain defines and adapters must satisfy.

A port is just an abstract interface expressed in domain vocabulary. The
application layer depends only on this abstraction - never on a concrete
adapter - which is what lets adapters be swapped freely.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from hexagonal_charts.charts.domain.models import ChartRequest, ChartResult


class ChartRendererPort(ABC):
    """Renders a validated chart request into a chart result."""

    @abstractmethod
    def render(self, request: ChartRequest) -> ChartResult:
        """Render ``request``.

        Implementations should raise
        :class:`hexagonal_charts.charts.domain.errors.ChartRenderingError` for
        any failure that is specific to the rendering mechanism (e.g. a
        library error), rather than letting the underlying exception escape.
        """
        raise NotImplementedError
