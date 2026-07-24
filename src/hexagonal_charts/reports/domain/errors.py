"""Reports-domain-specific errors, rooted in the shared taxonomy."""
from __future__ import annotations

from hexagonal_charts.shared.errors import ValidationError


class InvalidActivityQueryError(ValidationError):
    """The caller asked for an activity query that can never be valid."""
