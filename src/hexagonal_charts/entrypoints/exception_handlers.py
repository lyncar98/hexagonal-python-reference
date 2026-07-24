"""A generalized exception-to-HTTP mapping, registered once at startup.

Route handlers never catch a domain error themselves (see ``api.py`` -
there isn't a single ``try/except`` in it). Instead, every domain error
propagates up to whichever handler below matches the *broadest* category it
belongs to. Because handlers are registered by category
(``ValidationError``, ``NotFoundError``, ...) rather than by concrete class,
a domain can introduce a brand-new error type - as long as it subclasses
one of the shared categories - and it is mapped correctly with zero changes
here.
"""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from hexagonal_charts.shared.errors import (
    DomainError,
    NotFoundError,
    OperationFailedError,
    ValidationError,
)

_STATUS_BY_ERROR_CATEGORY: dict[type[DomainError], int] = {
    ValidationError: 422,
    NotFoundError: 404,
    OperationFailedError: 500,
    DomainError: 500,  # fallback for any category not listed above
}


def register_exception_handlers(app: FastAPI) -> None:
    for error_category, status_code in _STATUS_BY_ERROR_CATEGORY.items():
        app.add_exception_handler(error_category, _handler_returning(status_code))


def _handler_returning(status_code: int):
    async def _handle(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=status_code, content={"detail": str(exc)})

    return _handle
