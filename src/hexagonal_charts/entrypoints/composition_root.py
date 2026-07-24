"""Wires a container into the API module and builds the FastAPI app.

Kept separate from ``container.py`` so that tests can build their own
``AppContainer``, override specific providers with fakes, and pass it to
``create_app`` - without needing a second copy of the wiring logic.
"""
from __future__ import annotations

from fastapi import FastAPI

from hexagonal_charts.entrypoints import api
from hexagonal_charts.entrypoints.container import AppContainer


def create_app(container: AppContainer) -> FastAPI:
    container.wire(modules=[api])
    app = api.create_app()
    app.state.container = container
    return app


def build_app() -> FastAPI:
    return create_app(AppContainer())


app = build_app()
