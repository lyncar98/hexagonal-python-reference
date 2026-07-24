# Contributing

This repository is a small, deliberately minimal reference implementation of
a hexagonal (ports & adapters) architecture. Contributions that keep it small
and legible are welcome.

## Ground rules

- Keep the `domain` and `application` layers free of framework, I/O, and
  third-party imports. Adapters implement ports; they never get imported by
  the domain or application layers.
- Prefer adding a **second adapter** (e.g. an SVG renderer, an in-memory
  renderer) over adding options/flags to the existing one. The point of this
  repo is to demonstrate substitutability.
- New behavior should come with a test at the appropriate layer (unit test
  against a fake port, contract test for a real adapter, or an API test).

## Local setup

```bash
python -m venv .venv
. .venv/Scripts/activate   # or: source .venv/bin/activate
pip install -e ".[dev]"
```

## Running checks

```bash
pytest
ruff check .
mypy src
```

## Submitting changes

1. Fork and branch from `main`.
2. Keep pull requests focused on a single change.
3. Ensure `pytest`, `ruff`, and `mypy` all pass.
4. Describe the *why*, not just the *what*, in your PR description.
