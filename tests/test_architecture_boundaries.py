"""Architecture tests: enforce the dependency rules with static import analysis.

The dependency rules for this codebase are:

    entrypoints -> {charts, reports}.adapters   -> {charts, reports}.domain
    entrypoints -> {charts, reports}.application -> {charts, reports}.domain
    {charts, reports}.domain/application -> shared (only)

Concretely:

* The domain and application layers of a domain must never import a
  framework, a rendering/storage library, or a DI library.
* The domain and application layers of one domain must never import
  anything from another domain. This is what keeps ``charts`` and
  ``reports`` independently understandable, testable, and deployable.
* The shared kernel (``hexagonal_charts.shared``) must stay dependency-free
  and must never import from any domain - it's the one thing every domain
  is allowed to depend on, not a place for cross-domain logic to leak into.

This test statically inspects each module's imports (without executing
untrusted code) so a violation fails CI instead of being caught only in
review.
"""
from __future__ import annotations

import ast
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parent.parent / "src" / "hexagonal_charts"
REPO_ROOT = SRC_ROOT.parent.parent

FRAMEWORK_PREFIXES = {"fastapi", "matplotlib", "dependency_injector", "pydantic", "starlette"}
DOMAINS = {"charts", "reports"}


def _imported_module_names(py_file: Path) -> set[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    names: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)

    return names


def _matches_any_prefix(name: str, prefixes: set[str]) -> bool:
    return any(name == prefix or name.startswith(prefix + ".") for prefix in prefixes)


def _core_layer_files(domain: str, layer: str) -> list[Path]:
    return sorted((SRC_ROOT / domain / layer).rglob("*.py"))


def _assert_no_forbidden_imports(py_files: list[Path], forbidden_prefixes: set[str]) -> None:
    violations: list[str] = []

    for py_file in py_files:
        for imported in _imported_module_names(py_file):
            if _matches_any_prefix(imported, forbidden_prefixes):
                violations.append(f"{py_file.relative_to(REPO_ROOT)} imports '{imported}'")

    assert not violations, "Dependency rule violated:\n" + "\n".join(violations)


def test_no_domain_or_application_layer_imports_a_framework() -> None:
    for domain in DOMAINS:
        files = _core_layer_files(domain, "domain") + _core_layer_files(domain, "application")
        _assert_no_forbidden_imports(files, FRAMEWORK_PREFIXES)


def test_domains_do_not_import_each_others_core_layers() -> None:
    for domain in DOMAINS:
        other_domains = DOMAINS - {domain}
        forbidden = {f"hexagonal_charts.{other}" for other in other_domains}
        files = _core_layer_files(domain, "domain") + _core_layer_files(domain, "application")
        _assert_no_forbidden_imports(files, forbidden)


def test_domain_and_application_layers_never_import_adapters_or_entrypoints() -> None:
    forbidden = {
        f"hexagonal_charts.{domain}.adapters" for domain in DOMAINS
    } | {"hexagonal_charts.entrypoints"}

    for domain in DOMAINS:
        files = _core_layer_files(domain, "domain") + _core_layer_files(domain, "application")
        _assert_no_forbidden_imports(files, forbidden)


def test_shared_kernel_depends_on_nothing_in_this_codebase() -> None:
    files = sorted((SRC_ROOT / "shared").rglob("*.py"))
    forbidden = {f"hexagonal_charts.{domain}" for domain in DOMAINS} | {"hexagonal_charts.entrypoints"}

    _assert_no_forbidden_imports(files, forbidden)
