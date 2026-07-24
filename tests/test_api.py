"""End-to-end API tests, exercising the full composition through HTTP.

Each test builds its own ``AppContainer`` so that reports activity (an
in-memory singleton scoped to the container) never leaks between tests, and
so that provider overrides (used to simulate a rendering failure) don't
affect other tests.
"""
from __future__ import annotations

from dependency_injector import providers
from fastapi.testclient import TestClient

from hexagonal_charts.charts.application.use_cases import RenderChartUseCase
from hexagonal_charts.entrypoints.composition_root import create_app
from hexagonal_charts.entrypoints.container import AppContainer
from tests.fakes import FakeChartRenderer

VALID_PAYLOAD = {
    "title": "Signups by Week",
    "chart_type": "bar",
    "x_labels": ["W1", "W2", "W3"],
    "series": [{"name": "Trial", "values": [5, 8, 13]}],
}


def _client() -> TestClient:
    return TestClient(create_app(AppContainer()))


def test_health_endpoint() -> None:
    response = _client().get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_render_chart_defaults_to_matplotlib_png() -> None:
    response = _client().post("/charts", json=VALID_PAYLOAD)

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content.startswith(b"\x89PNG\r\n\x1a\n")


def test_render_chart_can_select_the_svg_backend() -> None:
    payload = {**VALID_PAYLOAD, "renderer": "svg"}

    response = _client().post("/charts", json=payload)

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/svg+xml"
    assert response.content.decode("utf-8").startswith("<svg")


def test_render_chart_rejects_invalid_request() -> None:
    bad_payload = {**VALID_PAYLOAD, "series": []}

    response = _client().post("/charts", json=bad_payload)

    assert response.status_code == 422
    assert "series" in response.json()["detail"]


def test_render_chart_maps_renderer_failures_to_500_via_the_generic_handler() -> None:
    container = AppContainer()
    container.render_chart_use_case_matplotlib.override(
        providers.Object(RenderChartUseCase(renderer=FakeChartRenderer(fail=True)))
    )
    client = TestClient(create_app(container))

    response = client.post("/charts", json=VALID_PAYLOAD)

    assert response.status_code == 500
    assert "fake renderer configured to fail" in response.json()["detail"]


def test_reports_endpoint_starts_empty() -> None:
    response = _client().get("/reports/recent")

    assert response.status_code == 200
    assert response.json() == []


def test_rendering_a_chart_is_recorded_and_visible_via_reports() -> None:
    client = _client()

    client.post("/charts", json=VALID_PAYLOAD)
    response = client.get("/reports/recent")

    assert response.status_code == 200
    records = response.json()
    assert len(records) == 1
    assert records[0]["subject"] == "Signups by Week"
    assert records[0]["category"] == "chart_rendered"


def test_reports_endpoint_rejects_a_non_positive_limit_via_the_generic_handler() -> None:
    response = _client().get("/reports/recent", params={"limit": 0})

    assert response.status_code == 422
    assert "positive" in response.json()["detail"]
