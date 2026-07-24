"""Charts-domain-specific errors, rooted in the shared taxonomy.

Adapters translate their own failure modes into these errors so that the
application layer (and anything above it, like a REST endpoint) never has
to know about matplotlib, SVG generation, or any other adapter detail.
"""
from __future__ import annotations

from hexagonal_charts.shared.errors import OperationFailedError, ValidationError


class InvalidChartRequestError(ValidationError):
    """The caller asked for a chart that can never be rendered."""


class ChartRenderingError(OperationFailedError):
    """A renderer failed to produce a chart for an otherwise valid request."""
