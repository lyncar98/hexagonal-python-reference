"""A small, generic error taxonomy shared by every domain.

Each domain defines its *own* specific error types (e.g.
``InvalidChartRequestError``), but roots them in one of these generic bases.
That lets a single, generic exception-handling layer
(``entrypoints/exception_handlers.py``) map any domain's errors to the right
HTTP status code, without the entrypoint layer needing to know about every
domain's specific exception classes.

This is deliberately the *only* module any domain's ``domain`` or
``application`` layer is allowed to import from outside itself.
"""
from __future__ import annotations


class DomainError(Exception):
    """Base class for all errors raised by any domain's core logic."""


class ValidationError(DomainError):
    """The caller asked for something that can never be valid."""


class NotFoundError(DomainError):
    """A referenced resource does not exist."""


class OperationFailedError(DomainError):
    """A valid request could not be completed by the underlying mechanism."""
