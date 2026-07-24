"""Domain models for the reports domain.

Note that ``ActivityRecord`` describes an activity in plain primitives
(strings, ints, a timestamp) rather than importing anything from the charts
domain. That's what keeps the two domains decoupled: reports doesn't need
to know a ``ChartResult`` exists, only that *some* activity happened.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class ActivityRecord:
    """A single record of something a domain did, for later summarization."""

    subject: str
    category: str
    detail: str
    occurred_at: datetime
