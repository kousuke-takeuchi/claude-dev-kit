#!/usr/bin/env python3
"""Check the docstring rules that ruff does not cover in the finished Python packages.

For each package listed in the scope file (``migrations/`` and ``tests/`` skipped at any
depth), it reports:

1. A module without a docstring.
2. A module-level class or function, or a method of a module-level class, without a
   docstring. Private names (``_name``) count. Names that start and end with ``__`` are
   exempt, except ``__init__`` and ``__call__``. Functions inside functions and classes
   inside classes (such as ``Meta``) are exempt.
3. A function or method with a docstring but no ``Args:`` section when it has a
   parameter other than ``self``, ``cls``, ``*args`` and ``**kwargs`` (and the names in
   ``--exempt``, for example ``request`` in Django views).

Run ruff with ``D`` (Google convention) and ``DOC201``/``DOC501`` next to it for the style,
``Returns:`` and ``Raises:`` sections.

Usage:
  python3 check_docstrings.py [--src DIR] [--scope FILE] [--exempt request ...]
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_test_coverage import read_scope, source_files  # noqa: E402

ALWAYS_EXEMPT = {"self", "cls"}
ARGS_SECTION = re.compile(r"^\s*Args:\s*$", re.MULTILINE)

Function = ast.FunctionDef | ast.AsyncFunctionDef


def needs_docstring(name: str) -> bool:
    """Tell whether a function or method name must have a docstring.

    Args:
        name: The function or method name.

    Returns:
        False for dunder names other than ``__init__`` and ``__call__``, True otherwise.
    """
    if name in {"__init__", "__call__"}:
        return True
    return not (name.startswith("__") and name.endswith("__"))


def named_parameters(node: Function, exempt: set[str]) -> list[str]:
    """Return the parameters that an ``Args:`` section must describe.

    Args:
        node: The function definition.
        exempt: Parameter names that need no description.

    Returns:
        Positional and keyword parameter names, without exempt names, ``*args`` and ``**kwargs``.
    """
    arguments = node.args
    names = [a.arg for a in [*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs]]
    return [name for name in names if name not in exempt]


def check_function(node: Function, qualname: str, path: str, exempt: set[str]) -> list[str]:
    """Check one module-level function or method of a module-level class.

    Args:
        node: The function definition.
        qualname: The dotted name shown in the report, such as ``Service.place``.
        path: The file path shown in the report.
        exempt: Parameter names that need no description.

    Returns:
        The problems found, one line each.
    """
    docstring = ast.get_docstring(node)
    if docstring is None:
        if needs_docstring(node.name):
            return [f"{path}:{node.lineno}: missing docstring: {qualname}"]
        return []
    if named_parameters(node, exempt) and not ARGS_SECTION.search(docstring):
        return [f"{path}:{node.lineno}: missing Args: section: {qualname}"]
    return []


def check_file(source: Path, shown: str, exempt: set[str] | None = None) -> list[str]:
    """Check the docstrings of one source file.

    Args:
        source: The Python file to read.
        shown: The path printed in each problem line.
        exempt: Parameter names that need no description, besides ``self`` and ``cls``.

    Returns:
        The problems found, one line each, in source order.
    """
    exempt = ALWAYS_EXEMPT | (exempt or set())
    tree = ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
    problems = [] if ast.get_docstring(tree) is not None else [f"{shown}:1: missing module docstring"]
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            problems += check_function(node, node.name, shown, exempt)
        elif isinstance(node, ast.ClassDef):
            if ast.get_docstring(node) is None:
                problems.append(f"{shown}:{node.lineno}: missing docstring: {node.name}")
            for member in node.body:
                if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    problems += check_function(member, f"{node.name}.{member.name}", shown, exempt)
    return problems


def main(argv: list[str] | None = None) -> int:
    """Run the checks and print a report.

    Args:
        argv: Command-line arguments without the program name.

    Returns:
        0 when every check passes, 1 otherwise.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--src", type=Path, default=Path.cwd(), help="source root the scope paths start from")
    parser.add_argument("--scope", type=Path, default=Path("reference_scope.txt"))
    parser.add_argument("--exempt", nargs="*", default=[], help="parameter names that need no Args: entry")
    args = parser.parse_args(argv)

    scope = read_scope(args.scope)
    src = args.src.resolve()
    problems: list[str] = []
    for package in scope:
        package_dir = src / package
        if not package_dir.is_dir():
            problems.append(f"scope entry is not a package directory: {package}")
            continue
        for source in source_files(package_dir):
            problems += check_file(source, source.relative_to(src).as_posix(), set(args.exempt))
    for problem in problems:
        print(problem)
    if problems:
        print(f"{len(problems)} problem(s).")
        return 1
    print(f"Docstring check passed for {len(scope)} package(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
