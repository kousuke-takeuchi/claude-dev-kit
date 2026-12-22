#!/usr/bin/env python3
"""Generate a bilingual Detailed Specification from test code.

Every test doubles as a specification clause:
  - pytest: ``def test_...`` (also inside ``class Test...``) whose docstring has exactly
    two lines: line 1 in English, line 2 in Japanese.
  - Vitest / Jest: ``it("English sentence")``, ``test(...)`` or ``it.each(...)("...")``
    with a ``// ja: 日本語文`` comment on the line immediately above.

Outputs (do not edit by hand): an English and a Japanese Markdown file, set in the
config file. Each clause is grouped by section (the directory of its tests) and module
(the test file name without ``test_`` and extensions).

Config (TOML, default ``spec.toml`` in the root; every key is optional)::

    [output]
    en = "docs/90-specification.md"
    ja = "docs/90-specification.ja.md"

    [sources]
    python = ["**/tests/test_*.py"]
    typescript = ["**/*.test.ts", "**/*.test.tsx"]
    exclude_dirs = [".venv", "node_modules", "dist", "build"]
    strip_prefixes = ["backend/", "src/"]   # removed from the front of a section path

    [nav]   # one line under each title, for links to the other language and nearby chapters
    en = "**日本語: [90-specification.ja.md](90-specification.ja.md)**"
    ja = "**English (canonical): [90-specification.md](90-specification.md)**"

    [sections]   # display titles and order; unlisted sections follow in name order
    "orders" = ["Orders", "注文"]

Usage:
  python3 gen_spec.py [--root DIR] [--config FILE]           # regenerate (exit 1 if a test has no clause)
  python3 gen_spec.py [--root DIR] [--config FILE] --check   # exit 1 if stale or a clause is missing (CI)

Needs Python 3.11 or later (``tomllib``).
"""

from __future__ import annotations

import argparse
import ast
import re
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

JA_RE = re.compile(r"[぀-ヿ㐀-鿿＀-￯]")
TS_JA = re.compile(r"^\s*//\s*ja:\s?(.*\S)\s*$")
TS_NAMED = re.compile(r"""^\s*(?:it|test)(?:\.each\(.*\))?\(\s*(["'`])(.+?)\1""")
TS_NAME_NEXT_LINE = re.compile(r"""^\s*(?:it|test)(?:\.each\(.*\))?\(\s*$""")
TS_EACH_OPEN = re.compile(r"""^\s*(?:it|test)\.each\(\s*\[\s*$""")
TS_QUOTED = re.compile(r"""^\s*(["'`])(.+?)\1""")
TS_EACH_CLOSE = re.compile(r"""^\s*\]\)\(\s*(["'`])(.+?)\1""")
SECTION_STOPS = ("tests", "test", "__tests__", "src")

DEFAULT_PY = ["**/tests/test_*.py"]
DEFAULT_TS = ["**/*.test.ts", "**/*.test.tsx", "**/*.test.js", "**/*.test.jsx"]
DEFAULT_EXCLUDE = [".venv", "venv", "node_modules", "dist", "build", ".git"]


@dataclass(frozen=True)
class Clause:
    """One specification clause read from one test."""

    section: str
    module: str
    test_id: str
    en: str
    ja: str


@dataclass(frozen=True)
class Missing:
    """A test without a valid clause, and why."""

    path: str
    line: int
    test_id: str
    reason: str


@dataclass
class Config:
    """The settings read from the TOML config file, with defaults."""

    out_en: str = "docs/90-specification.md"
    out_ja: str = "docs/90-specification.ja.md"
    python: list[str] = field(default_factory=lambda: list(DEFAULT_PY))
    typescript: list[str] = field(default_factory=lambda: list(DEFAULT_TS))
    exclude_dirs: list[str] = field(default_factory=lambda: list(DEFAULT_EXCLUDE))
    strip_prefixes: list[str] = field(default_factory=list)
    nav_en: str = ""
    nav_ja: str = ""
    sections: dict[str, tuple[str, str]] = field(default_factory=dict)


def load_config(path: Path | None) -> Config:
    """Read the config file, or return the defaults when there is none.

    Args:
        path: The TOML file, or None.

    Returns:
        The config.
    """
    config = Config()
    if path is None or not path.exists():
        return config
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    output, sources, nav = data.get("output", {}), data.get("sources", {}), data.get("nav", {})
    config.out_en = output.get("en", config.out_en)
    config.out_ja = output.get("ja", config.out_ja)
    config.python = list(sources.get("python", config.python))
    config.typescript = list(sources.get("typescript", config.typescript))
    config.exclude_dirs = list(sources.get("exclude_dirs", config.exclude_dirs))
    config.strip_prefixes = list(sources.get("strip_prefixes", config.strip_prefixes))
    config.nav_en = nav.get("en", "")
    config.nav_ja = nav.get("ja", "")
    config.sections = {key: (value[0], value[1]) for key, value in data.get("sections", {}).items()}
    return config


def check_pair(lines: list[str]) -> str | None:
    """Check that a clause is one English line followed by one Japanese line.

    Args:
        lines: The non-empty lines of the clause.

    Returns:
        None when valid, otherwise the reason.
    """
    if len(lines) != 2:
        return "needs exactly two lines: English, then Japanese"
    en, ja = lines
    if JA_RE.search(en):
        return "first line must be English"
    if not JA_RE.search(ja):
        return "second line must be Japanese"
    return None


def _test_nodes(tree: ast.Module):
    """Yield the test functions of a module, including methods of ``Test*`` classes.

    Args:
        tree: The parsed module.

    Yields:
        ``(test_id, node)`` pairs in source order.
    """
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            yield node.name, node
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)) and sub.name.startswith("test_"):
                    yield f"{node.name}.{sub.name}", sub


def parse_py(path: Path, section: str, module: str) -> tuple[list[Clause], list[Missing]]:
    """Read the clauses of one pytest file.

    Args:
        path: The test file.
        section: The section the clauses belong to.
        module: The module name shown under the section.

    Returns:
        The clauses found and the tests without a valid clause.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    clauses: list[Clause] = []
    missing: list[Missing] = []
    for test_id, node in _test_nodes(tree):
        doc = ast.get_docstring(node) or ""
        lines = [line.strip() for line in doc.splitlines() if line.strip()]
        problem = check_pair(lines)
        if problem:
            missing.append(Missing(str(path), node.lineno, test_id, problem))
        else:
            clauses.append(Clause(section, module, test_id, lines[0], lines[1]))
    return clauses, missing


def parse_ts(path: Path, section: str, module: str) -> tuple[list[Clause], list[Missing]]:
    """Read the clauses of one Vitest or Jest file.

    Args:
        path: The test file.
        section: The section the clauses belong to.
        module: The module name shown under the section.

    Returns:
        The clauses found and the tests without a valid clause.
    """
    clauses: list[Clause] = []
    missing: list[Missing] = []
    pending_ja: str | None = None
    awaiting: tuple[str, int, str | None] | None = None  # (mode, line, ja)

    def record(name: str, line: int, ja: str | None) -> None:
        """Add one test as a clause or as missing.

        Args:
            name: The English test name.
            line: The line of the test.
            ja: The Japanese comment, or None.
        """
        if ja is None:
            missing.append(Missing(str(path), line, name, "missing `// ja:` comment on the line above"))
            return
        problem = check_pair([name, ja])
        if problem:
            missing.append(Missing(str(path), line, name, problem))
        else:
            clauses.append(Clause(section, module, name, name, ja))

    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if awaiting is not None:
            mode, start, ja = awaiting
            match = (TS_QUOTED if mode == "next" else TS_EACH_CLOSE).match(line)
            if match:
                record(match.group(2), start, ja)
                awaiting = None
            continue
        match = TS_JA.match(line)
        if match:
            pending_ja = match.group(1)
            continue
        match = TS_NAMED.match(line)
        if match:
            record(match.group(2), number, pending_ja)
            pending_ja = None
            continue
        if TS_EACH_OPEN.match(line):
            awaiting = ("each", number, pending_ja)
            pending_ja = None
            continue
        if TS_NAME_NEXT_LINE.match(line):
            awaiting = ("next", number, pending_ja)
            pending_ja = None
            continue
        if line.strip():
            pending_ja = None
    return clauses, missing


def module_name(path: Path) -> str:
    """Return the module name of a test file: its name without ``test_`` and extensions.

    Args:
        path: The test file.

    Returns:
        The module name.
    """
    stem = path.name.split(".")[0]
    return stem[len("test_"):] if stem.startswith("test_") else stem


def section_of(rel: Path, strip_prefixes: list[str]) -> str:
    """Return the dotted section of a test file from its directories.

    The directories before the first ``tests``, ``test``, ``__tests__`` or ``src`` form the
    section; without such a directory, all directories do. Configured prefixes are removed first.

    Args:
        rel: The test file path relative to the root.
        strip_prefixes: Path prefixes to remove, such as ``backend/``.

    Returns:
        The section, or ``root`` for a file at the top level.
    """
    text = rel.as_posix()
    for prefix in strip_prefixes:
        if text.startswith(prefix):
            text = text[len(prefix):]
            break
    parts = Path(text).parts[:-1]
    for index, part in enumerate(parts):
        if part in SECTION_STOPS:
            parts = parts[:index]
            break
    return ".".join(parts) or "root"


def collect(root: Path, config: Config) -> tuple[list[Clause], list[Missing]]:
    """Read every clause under the root.

    Args:
        root: The project root.
        config: The settings.

    Returns:
        All clauses and all tests without a valid clause.
    """
    clauses: list[Clause] = []
    missing: list[Missing] = []
    for patterns, parser in ((config.python, parse_py), (config.typescript, parse_ts)):
        seen: set[Path] = set()
        for pattern in patterns:
            for path in sorted(root.glob(pattern)):
                rel = path.relative_to(root)
                if path in seen or set(rel.parts) & set(config.exclude_dirs):
                    continue
                seen.add(path)
                found, lost = parser(path, section_of(rel, config.strip_prefixes), module_name(path))
                clauses += found
                missing += lost
    return clauses, missing


def render(clauses: list[Clause], lang: str, config: Config, regen: str) -> str:
    """Render the specification in one language.

    Args:
        clauses: All clauses.
        lang: ``en`` or ``ja``.
        config: The settings (section titles and the navigation line).
        regen: The command that regenerates the file, shown in the header.

    Returns:
        The Markdown text.
    """
    order = list(config.sections) + sorted({c.section for c in clauses} - set(config.sections))
    present = [s for s in order if any(c.section == s for c in clauses)]
    nav = config.nav_en if lang == "en" else config.nav_ja
    if lang == "en":
        out = ["# Detailed Specification", ""]
        out += [nav, ""] if nav else []
        out += [
            "> **Generated from the test suite: do not edit by hand.**",
            "> Every clause below is enforced by an automated test; the test id is shown in gray.",
            f"> Regenerate with `{regen}` after changing tests.",
            "",
            f"{len(clauses)} specification clauses across {len(present)} areas.",
        ]
    else:
        out = ["# 詳細仕様書", ""]
        out += [nav, ""] if nav else []
        out += [
            "> **テストから自動で作る。手で編集しない。**",
            "> 以下の各項目は自動テストで検証している（灰色はテストの ID）。",
            f"> テストを変えたら `{regen}` で作り直す。",
            "",
            f"全{len(present)}領域、**{len(clauses)}項目**。",
        ]
    for section in present:
        title = config.sections.get(section, (section, section))[0 if lang == "en" else 1]
        out += ["", f"## {title}"]
        in_section = [c for c in clauses if c.section == section]
        for module in sorted({c.module for c in in_section}):
            out += ["", f"### {module}", ""]
            for c in in_section:
                if c.module == module:
                    out.append(f"- {c.en if lang == 'en' else c.ja} <sub>`{c.test_id}`</sub>")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Run the command line.

    Args:
        argv: Command-line arguments without the program name.

    Returns:
        0 on success, 1 when a clause is missing or (with ``--check``) the files are stale.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="project root (default: current directory)")
    parser.add_argument("--config", type=Path, help="TOML config (default: <root>/spec.toml when present)")
    parser.add_argument("--check", action="store_true", help="fail if the files are stale or clauses are missing")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    config = load_config(args.config or root / "spec.toml")
    clauses, missing = collect(root, config)
    for m in missing:
        print(f"MISSING SPEC: {m.path}:{m.line} {m.test_id}: {m.reason}", file=sys.stderr)
    outputs = {"en": root / config.out_en, "ja": root / config.out_ja}
    regen = "python3 gen_spec.py"
    rendered = {lang: render(clauses, lang, config, regen) for lang in outputs}
    if args.check:
        stale = [str(path.relative_to(root)) for lang, path in outputs.items()
                 if not path.exists() or path.read_text(encoding="utf-8") != rendered[lang]]
        if stale:
            print("STALE spec files (run gen_spec.py): " + ", ".join(stale), file=sys.stderr)
        return 1 if stale or missing else 0
    for lang, path in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered[lang], encoding="utf-8")
    print(f"wrote {len(clauses)} clauses to {config.out_en} and {config.out_ja}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
