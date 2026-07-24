"""Entrypoints: how the outside world drives the application.

This package is the only place allowed to know about *both* domains at
once, wire concrete adapters to ports (the composition root), and expose
use cases over a transport - here, a REST API.
"""
