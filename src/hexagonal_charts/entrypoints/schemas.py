"""HTTP-facing request/response models.

These are intentionally kept separate from each domain's models. The API
can evolve its wire format without touching either domain, and vice versa.
This module is one of the few allowed to import both domains' models,
since translating between "the wire" and "the domains" is exactly what an
entrypoint is for.
"""
from __future__ import annotations

from pydantic import BaseModel, Field

from hexagonal_charts.charts.domain.models import (
    ChartRequest,
    ChartType,
    DataSeries,
    RendererBackend,
)
from hexagonal_charts.reports.domain.models import ActivityRecord


class DataSeriesDTO(BaseModel):
    name: str
    values: list[float]


class ChartRequestDTO(BaseModel):
    title: str
    chart_type: ChartType = ChartType.BAR
    renderer: RendererBackend = RendererBackend.MATPLOTLIB
    x_labels: list[str] = Field(default_factory=list)
    series: list[DataSeriesDTO] = Field(default_factory=list)

    def to_domain(self) -> ChartRequest:
        return ChartRequest(
            title=self.title,
            chart_type=self.chart_type,
            renderer=self.renderer,
            x_labels=tuple(self.x_labels),
            series=tuple(
                DataSeries(name=item.name, values=tuple(item.values)) for item in self.series
            ),
        )


class ActivityRecordDTO(BaseModel):
    subject: str
    category: str
    detail: str
    occurred_at: str

    @classmethod
    def from_domain(cls, record: ActivityRecord) -> ActivityRecordDTO:
        return cls(
            subject=record.subject,
            category=record.category,
            detail=record.detail,
            occurred_at=record.occurred_at.isoformat(),
        )
