"""The REST entrypoint.

Notice what's absent: there is no ``try/except`` in either route handler.
Domain errors propagate to the generic handlers registered in
``exception_handlers.py``. And there is no ``if renderer == "svg": import
svg_renderer`` - both renderer use cases are resolved by the DI container
and selected with a plain conditional, so the route never imports an
adapter module.
"""
from __future__ import annotations

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, FastAPI, Query
from fastapi.responses import Response

from hexagonal_charts.charts.application.use_cases import RenderChartUseCase
from hexagonal_charts.charts.domain.models import RendererBackend
from hexagonal_charts.entrypoints.container import AppContainer
from hexagonal_charts.entrypoints.exception_handlers import register_exception_handlers
from hexagonal_charts.entrypoints.schemas import ActivityRecordDTO, ChartRequestDTO
from hexagonal_charts.reports.application.use_cases import (
    ListRecentActivityUseCase,
    RecordActivityUseCase,
)

charts_router = APIRouter(prefix="/charts", tags=["charts"])
reports_router = APIRouter(prefix="/reports", tags=["reports"])


@charts_router.post(
    "",
    responses={
        422: {"description": "Invalid chart request"},
        500: {"description": "Rendering failed"},
    },
)
@inject
def render_chart(
    body: ChartRequestDTO,
    matplotlib_use_case: RenderChartUseCase = Depends(
        Provide[AppContainer.render_chart_use_case_matplotlib]
    ),
    svg_use_case: RenderChartUseCase = Depends(Provide[AppContainer.render_chart_use_case_svg]),
    record_activity_use_case: RecordActivityUseCase = Depends(
        Provide[AppContainer.record_activity_use_case]
    ),
) -> Response:
    use_case = svg_use_case if body.renderer is RendererBackend.SVG else matplotlib_use_case
    result = use_case.execute(body.to_domain())

    record_activity_use_case.execute(
        subject=result.request_title,
        category="chart_rendered",
        detail=f"{result.renderer.value} renderer, {result.series_count} series",
    )

    return Response(content=result.payload, media_type=result.content_type)


@reports_router.get("/recent", responses={422: {"description": "Invalid query"}})
@inject
def list_recent_activity(
    limit: int = Query(default=10),
    list_recent_activity_use_case: ListRecentActivityUseCase = Depends(
        Provide[AppContainer.list_recent_activity_use_case]
    ),
) -> list[ActivityRecordDTO]:
    records = list_recent_activity_use_case.execute(limit=limit)
    return [ActivityRecordDTO.from_domain(record) for record in records]


def create_app() -> FastAPI:
    app = FastAPI(
        title="Hexagonal Charts",
        description=(
            "A minimal ports & adapters reference implementation, with two "
            "independent domains sharing a small error-handling kernel."
        ),
        version="0.2.0",
    )
    register_exception_handlers(app)
    app.include_router(charts_router)
    app.include_router(reports_router)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
