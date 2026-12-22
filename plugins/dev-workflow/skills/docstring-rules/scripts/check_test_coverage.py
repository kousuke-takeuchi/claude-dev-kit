#!/usr/bin/env python3
"""Check that every public symbol of the finished Python packages has unit tests.

Two checks run for each package listed in the scope file:

1. Execution: a body line of each public function and method ran in the test suite
   (read from a coverage.py JSON report: ``pytest --cov --cov-report=json``).
2. Reference: the name of each public symbol, except those in view files, appears in
   the package's ``tests/`` directory.

With ``--pyproject``, it also checks that no finished package is still excluded from
ruff's ``D`` (pydocstyle) rules in ``per-file-ignores``.

Scope file: one package per line, as a dotted name (``myapp.orders``) or a path
(``myapp/orders``) relative to ``--src``. ``#`` starts a comment.

Allowed file (optional, ``--allowed``): one ``dotted.name  # reason`` per line for symbols
that tests cannot reach in a meaningful way. Keep it short.

A function whose whole body sits on its ``def`` line has no body line apart from the def
line, which runs at import. Such a function is always reported; give it a multi-line body.

Usage:
  python3 check_test_coverage.py --coverage coverage.json [--src DIR] [--scope FILE]
                                 [--pyproject FILE] [--allowed FILE] [--view-files views.py ...]
"""

from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import re
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

DEFAULT_VIEW_FILES = ("views.py",)
SKIPPED_DIRS = {"migrations", "tests"}


@dataclass(frozen=True)
class Symbol:
    """A public function, class or method found in a source file."""

    qualname: str
    name: str
    kind: str
    body_lines: frozenset[int]
    is_view: bool
    module: str = ""


def read_scope(path: Path) -> list[str]:
    """Read the finished packages from the scope file.

    Args:
        path: The scope file, one dotted package or package path per line.

    Returns:
        The package paths (``a/b``) in file order.
    """
    packages = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if line:
            packages.append(line.strip("/") if "/" in line else line.replace(".", "/"))
    return packages


def read_allowed(path: Path | None) -> dict[str, str]:
    """Read the allowed symbols and their reasons.

    Args:
        path: The allowed file, or None.

    Returns:
        A mapping from dotted symbol name to reason.
    """
    if path is None:
        return {}
    allowed = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        name, _, reason = raw.partition("#")
        if name.strip():
            allowed[name.strip()] = reason.strip()
    return allowed


def source_files(package_dir: Path) -> list[Path]:
    """Return the package's source files outside migrations and tests.

    Args:
        package_dir: Directory of the package to scan.

    Returns:
        Sorted ``.py`` paths that are not under a ``migrations`` or ``tests`` directory at any depth.
    """
    return sorted(p for p in package_dir.rglob("*.py") if not SKIPPED_DIRS & set(p.relative_to(package_dir).parts[:-1]))


def _body_lines(node: ast.FunctionDef | ast.AsyncFunctionDef) -> frozenset[int]:
    """Return the line numbers of a function body without its docstring and def line.

    Args:
        node: The function definition.

    Returns:
        The body's line numbers.
    """
    body = node.body
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
        body = body[1:]
    lines: set[int] = set()
    for statement in body:
        lines.update(range(statement.lineno, (statement.end_lineno or statement.lineno) + 1))
    lines.discard(node.lineno)
    return frozenset(lines)


def public_symbols(path: Path, module: str = "", view_files: tuple[str, ...] = DEFAULT_VIEW_FILES) -> list[Symbol]:
    """List the public functions, classes and methods of one source file.

    Args:
        path: The Python source file.
        module: The dotted module name, used as the prefix of reported names.
        view_files: File names whose symbols skip the reference check.

    Returns:
        The symbols in source order. Methods follow their class.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    is_view = path.name in view_files
    symbols: list[Symbol] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
            symbols.append(Symbol(node.name, node.name, "function", _body_lines(node), is_view, module))
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            symbols.append(Symbol(node.name, node.name, "class", frozenset(), is_view, module))
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and not item.name.startswith("_"):
                    symbols.append(Symbol(f"{node.name}.{item.name}", item.name, "method", _body_lines(item), is_view, module))
    return symbols


def full_name(symbol: Symbol) -> str:
    """Return the reported name of a symbol, prefixed with its module when known.

    Args:
        symbol: The symbol.

    Returns:
        The dotted name.
    """
    return f"{symbol.module}.{symbol.qualname}" if symbol.module else symbol.qualname


def missing_execution(symbols: list[Symbol], executed: set[int], allowed: dict[str, str] | None = None) -> list[str]:
    """Report the symbols of one file whose body never ran.

    Args:
        symbols: The symbols of one file, from ``public_symbols``.
        executed: The executed line numbers of that file.
        allowed: Symbols to skip.

    Returns:
        Names of functions and methods with no executed body line, and of classes that
        have public methods none of which ran.
    """
    allowed = allowed or {}
    missing = []
    for symbol in symbols:
        if full_name(symbol) in allowed:
            continue
        if symbol.kind == "class":
            methods = [s for s in symbols if s.kind == "method" and s.qualname.startswith(symbol.qualname + ".")]
            if methods and not any(m.body_lines & executed for m in methods):
                missing.append(full_name(symbol))
        elif not symbol.body_lines & executed:
            missing.append(full_name(symbol))
    return missing


def missing_references(symbols: list[Symbol], test_text: str, allowed: dict[str, str] | None = None) -> list[str]:
    """Report the non-view symbols whose name never appears in the tests.

    Args:
        symbols: Symbols from ``public_symbols``.
        test_text: The concatenated text of the package's test files.
        allowed: Symbols to skip.

    Returns:
        Names of the symbols not mentioned as a whole word.
    """
    allowed = allowed or {}
    return [
        full_name(symbol)
        for symbol in symbols
        if not symbol.is_view and full_name(symbol) not in allowed and not re.search(rf"\b{re.escape(symbol.name)}\b", test_text)
    ]


def ignored_scope_packages(scope: list[str], pyproject: Path) -> list[str]:
    """Report finished packages that ruff still excludes from the D rules.

    Args:
        scope: Package paths.
        pyproject: The ``pyproject.toml`` with ``[tool.ruff.lint.per-file-ignores]``.

    Returns:
        The packages for which a ``per-file-ignores`` key matches a source path inside the
        package and lists a code starting with ``D``.
    """
    config = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    ignores = config.get("tool", {}).get("ruff", {}).get("lint", {}).get("per-file-ignores", {})
    d_keys = [key for key, rules in ignores.items() if any(rule.startswith("D") for rule in rules)]
    return [
        package
        for package in scope
        if any(fnmatch.fnmatchcase(path, key) for key in d_keys for path in (f"{package}/__init__.py", f"{package}/x.py"))
    ]


def main(argv: list[str] | None = None) -> int:
    """Run the checks and print a report.

    Args:
        argv: Command-line arguments without the program name.

    Returns:
        0 when every check passes, 1 otherwise.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--coverage", required=True, type=Path, help="coverage.py JSON report")
    parser.add_argument("--src", type=Path, default=Path.cwd(), help="source root the scope paths start from")
    parser.add_argument("--scope", type=Path, default=Path("reference_scope.txt"))
    parser.add_argument("--pyproject", type=Path, help="pyproject.toml to check ruff's per-file-ignores")
    parser.add_argument("--allowed", type=Path, help="allowed symbols file")
    parser.add_argument("--view-files", nargs="+", default=list(DEFAULT_VIEW_FILES), help="file names that skip the reference check")
    args = parser.parse_args(argv)

    scope = read_scope(args.scope)
    allowed = read_allowed(args.allowed)
    report = json.loads(args.coverage.read_text(encoding="utf-8"))["files"]
    src = args.src.resolve()
    problems: list[str] = []
    if args.pyproject:
        problems += [f"ruff still ignores D for finished package {p}" for p in ignored_scope_packages(scope, args.pyproject)]
    for package in scope:
        package_dir = src / package
        if not package_dir.is_dir():
            problems.append(f"scope entry is not a package directory: {package}")
            continue
        tests_dir = package_dir / "tests"
        test_text = "\n".join(p.read_text(encoding="utf-8") for p in sorted(tests_dir.rglob("*.py"))) if tests_dir.exists() else ""
        for source in source_files(package_dir):
            relative = source.relative_to(src).as_posix()
            module = relative.removesuffix(".py").removesuffix("/__init__").replace("/", ".")
            symbols = public_symbols(source, module, tuple(args.view_files))
            entry = report.get(relative) or report.get(str(source)) or {}
            executed = set(entry.get("executed_lines", []))
            problems += [f"not executed by tests: {name}" for name in missing_execution(symbols, executed, allowed)]
            problems += [f"not referenced in {package}/tests: {name}" for name in missing_references(symbols, test_text, allowed)]
    for problem in problems:
        print(problem)
    if problems:
        print(f"{len(problems)} problem(s).")
        return 1
    print(f"Test coverage check passed for {len(scope)} package(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
