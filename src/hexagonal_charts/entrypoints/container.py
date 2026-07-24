"""The composition root, expressed as a declarative DI container.

This is the *only* module in the codebase that imports a concrete adapter
alongside an application-layer use case for more than one domain. Adding a
third renderer, or swapping the reports storage backend, means adding or
changing a provider here - nothing in ``domain/``, ``application/``, or the
API routes needs to change.
"""
from __future__ import annotations

from dependency_injector import containers, providers

from hexagonal_charts.charts.adapters.matplotlib_renderer import MatplotlibChartRenderer
from hexagonal_charts.charts.adapters.svg_renderer import SvgChartRenderer
from hexagonal_charts.charts.application.use_cases import RenderChartUseCase
from hexagonal_charts.reports.adapters.in_memory_repository import InMemoryActivityRepository
from hexagonal_charts.reports.application.use_cases import (
    ListRecentActivityUseCase,
    RecordActivityUseCase,
)


class AppContainer(containers.DeclarativeContainer):
    # --- charts domain: two adapters behind the same port ---
    matplotlib_renderer = providers.Singleton(MatplotlibChartRenderer)
    svg_renderer = providers.Singleton(SvgChartRenderer)

    render_chart_use_case_matplotlib = providers.Factory(
        RenderChartUseCase, renderer=matplotlib_renderer
    )
    render_chart_use_case_svg = providers.Factory(RenderChartUseCase, renderer=svg_renderer)

    # --- reports domain ---
    activity_repository = providers.Singleton(InMemoryActivityRepository)

    record_activity_use_case = providers.Factory(
        RecordActivityUseCase, repository=activity_repository
    )
    list_recent_activity_use_case = providers.Factory(
        ListRecentActivityUseCase, repository=activity_repository
    )
