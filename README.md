# Hexagonal Python Reference (`Hexagonal Charts`)

> **Companion framework:** This repository is the standalone, zero-framework worked example of multi-domain hexagonal architecture in Python. For the full 12-package composable ports-and-adapters library (`aequum-core`, `aequum-di`, `aequum-fastapi`, `aequum-sqlalchemy`, `aequum-resilience`, etc.), see **[`lyncar98/aequum`](https://github.com/lyncar98/aequum)**.

A small, runnable reference implementation of a **hexagonal (ports &
adapters) architecture at multi-domain scale**: two independent domains,
sharing only a small error-handling kernel, composed together through a
declarative DI container and REST API.

This isn't a framework or a library you should depend on - it's a worked
example of a dependency direction and a way of organizing code, extracted
and generalized from a production system's internal architecture.

## The idea in one picture

```mermaid
flowchart LR
    Client[HTTPClient] --> ChartsRoute["POST /charts"]
    Client --> ReportsRoute["GET /reports/recent"]

    ChartsRoute --> RenderUseCase[RenderChartUseCase]
    RenderUseCase --> RendererPort[ChartRendererPort]
    MatplotlibAdapter[MatplotlibRenderer] --> RendererPort
    SvgAdapter[SvgRenderer] --> RendererPort

    ChartsRoute -->|"records activity"| RecordUseCase[RecordActivityUseCase]
    ReportsRoute --> ListUseCase[ListRecentActivityUseCase]
    RecordUseCase --> RepoPort[ActivityRepositoryPort]
    ListUseCase --> RepoPort
    InMemoryAdapter[InMemoryActivityRepository] --> RepoPort

    Container[AppContainer] --> ChartsRoute
    Container --> ReportsRoute
    Container --> MatplotlibAdapter
    Container --> SvgAdapter
    Container --> InMemoryAdapter
```

Two things are being demonstrated at once:

1. **Substitutable adapters.** The charts domain has *two* real
   implementations of `ChartRendererPort` - one backed by matplotlib, one
   built from nothing but the standard library (hand-rolled SVG). Either
   can be selected per-request, and neither the use case nor the route
   knows which one it's talking to.
2. **Independent domains sharing a small kernel.** `charts` and `reports`
   never import each other's domain or application code. The only thing
   they share is a four-class error taxonomy in `shared/errors.py`. The
   entrypoint layer is the one place allowed to know both domains exist,
   and it's where they're composed (rendering a chart also records an
   activity entry).

## Why this matters

The dependency rule - inner layers never import outer layers, and sibling
domains never import each other - is what makes each piece independently
testable, replaceable, and understandable on its own:

- `charts/domain/`, `charts/application/`, `reports/domain/`, and
  `reports/application/` have **zero** third-party, framework, or
  cross-domain imports. They only depend on `shared/`.
- `charts/adapters/` and `reports/adapters/` implement domain-defined ports
  and are the only places matplotlib, SVG generation, or storage details
  live.
- `entrypoints/` is the only place FastAPI and the DI container are
  imported, and the only place either domain's use cases are wired to a
  concrete adapter.

Four tests in `tests/test_architecture_boundaries.py` enforce these rules
statically by parsing imports with `ast`, so a violation fails CI rather
than surviving into review.

## Repository map

```
src/hexagonal_charts/
  shared/
    errors.py           DomainError / ValidationError / NotFoundError /
                         OperationFailedError - the only thing every domain
                         may depend on outside itself.
  charts/
    domain/              Models, errors, and ChartRendererPort.
    application/          RenderChartUseCase: validates, then delegates.
    adapters/
      matplotlib_renderer.py   Renders PNG via matplotlib.
      svg_renderer.py          Renders SVG via stdlib only - proves the
                                port can be satisfied without matplotlib.
  reports/
    domain/              ActivityRecord and ActivityRepositoryPort.
    application/           RecordActivityUseCase, ListRecentActivityUseCase.
    adapters/
      in_memory_repository.py  A thread-safe in-memory repository.
  entrypoints/
    schemas.py            HTTP DTOs; the only module allowed to import both
                           domains' models, to translate wire <-> domain.
    container.py           AppContainer: the declarative DI composition
                            root (dependency-injector).
    exception_handlers.py  Maps shared error *categories* to HTTP status
                            codes, registered once - no per-route try/except.
    api.py                 Routes, resolved via Provide[...] markers.
    composition_root.py    Wires a container into the API module.
tests/
  test_charts_use_cases.py               Unit tests, fake renderer port.
  test_reports_use_cases.py              Unit tests, fake repository port.
  test_matplotlib_renderer.py            Contract test, real adapter.
  test_svg_renderer.py                   Contract test, real adapter.
  test_in_memory_activity_repository.py  Contract test, real adapter.
  test_api.py                            End-to-end HTTP + cross-domain +
                                          exception-mapping + DI override.
  test_architecture_boundaries.py        Static import-boundary enforcement.
```

## Running it locally

```bash
python -m venv .venv
. .venv/Scripts/activate   # or: source .venv/bin/activate
pip install -e ".[dev]"

uvicorn hexagonal_charts.entrypoints.composition_root:app --reload
```

Then, in another terminal:

```bash
# Render with the default (matplotlib) backend
curl -X POST http://127.0.0.1:8000/charts \
  -H "Content-Type: application/json" \
  -d '{
        "title": "Signups by Week",
        "chart_type": "bar",
        "x_labels": ["W1", "W2", "W3"],
        "series": [{"name": "Trial", "values": [5, 8, 13]}]
      }' \
  --output chart.png

# Same request, swapped to the SVG backend - nothing else changes
curl -X POST http://127.0.0.1:8000/charts \
  -H "Content-Type: application/json" \
  -d '{
        "title": "Signups by Week",
        "renderer": "svg",
        "chart_type": "bar",
        "x_labels": ["W1", "W2", "W3"],
        "series": [{"name": "Trial", "values": [5, 8, 13]}]
      }' \
  --output chart.svg

# Every chart you render is recorded by the reports domain
curl http://127.0.0.1:8000/reports/recent
```

No API keys, database, or network access are required - everything here
runs offline and deterministically.

## Running the tests

```bash
pytest
ruff check .
mypy src
```

## Design decisions

**Why a DI container instead of a bare factory function?** A single
`build_app()` function works fine for one adapter. It stops scaling once
you have two adapters per port, provider overrides for tests, and a second
domain to wire. `entrypoints/container.py` makes every wiring decision
declarative and inspectable in one place, and lets tests override a single
provider (see `test_render_chart_maps_renderer_failures_to_500_via_the_generic_handler`
in `tests/test_api.py`) without touching the route or the use case.

**Why map error *categories* to status codes instead of catching
exceptions per-route?** Look at `entrypoints/api.py`: there is no
`try/except` in either route handler. `shared/errors.py` defines four
categories; `exception_handlers.py` registers one handler per category.
Any domain can introduce a new concrete error type - as long as it
subclasses one of those four - and it's mapped to the right HTTP status
with zero changes to the entrypoint. This is what keeps route handlers
readable as the number of failure modes grows.

**Why keep `charts` and `reports` from importing each other?** It's tempting
to have the charts domain directly call into reports when a chart is
rendered. That would work today, but it means charts can no longer be
understood, tested, or deployed without reports, and vice versa. Instead,
the *entrypoint* - which is allowed to know both exist - calls both use
cases after a successful render. If reports needs to move to its own
service later, only `entrypoints/api.py` changes.

**Why does the SVG adapter avoid matplotlib entirely?** To make
substitutability a fact, not a claim. If both adapters happened to share a
plotting library, "swap the adapter" could look easy while secretly
depending on that library's API. Two adapters with nothing in common still
satisfying the same `ChartRendererPort` is the actual proof.

## Adding a third adapter or a third domain

- **A third renderer:** add a module to `charts/adapters/`, add a provider
  and a `render_chart_use_case_<name>` factory to `AppContainer`, and add a
  branch in `api.py`'s renderer selection. `charts/domain/`,
  `charts/application/`, and every existing test are untouched.
- **A third domain:** create `<name>/domain/`, `<name>/application/`,
  `<name>/adapters/` following the same shape as `reports/`. Wire its
  use cases into `AppContainer`, and compose it from `entrypoints/api.py`.
  `test_architecture_boundaries.py`'s domain set is a single constant
  (`DOMAINS`) to extend so the new domain gets the same enforcement for
  free.

If those are the only changes required, the architecture is doing its job.

## Provenance

This code is an original, generalized extraction of an architectural
pattern used in a production system. It intentionally contains no
production data, business logic, credentials, or identifying details -
just the ports & adapters shape, demonstrated with a self-contained example.

## License

MIT - see [LICENSE](LICENSE).
