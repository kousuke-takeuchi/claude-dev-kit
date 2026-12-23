#!/usr/bin/env python3
"""Check the project's documents against the doc-structure rules.

Checks (each one can be switched off or tuned in the config):

1. links: every local link and image target in a document exists (fenced code is ignored).
2. mermaid: no flowchart node ID in a ``mermaid`` block is a reserved word (``end``, ``graph``, ...),
   which would stop the whole diagram from rendering.
3. required: the listed files exist.
4. index: every public doc is linked from the public index, every internal doc from the internal index.
   A ``.ja.md`` twin counts as listed when its canonical document is listed.
5. bilingual: every numbered public doc ``NN-name.md`` has a ``NN-name.ja.md`` twin (and the other way),
   and each of them links to its twin near the top.
6. internal_header: every internal doc (except the index) starts with the header fields
   (作成日, 更新日, 対象読者, 関連文書 by default).
7. drawio: every ``docs/diagrams/<name>.drawio`` has an exported ``docs/images/<name>.svg``.
8. trademark: the first mention of a product name in each document carries the sign (for example ®).
9. forbidden: no document contains a listed word (removed screens, old commands, old product names).

Config (TOML, default ``docs-check.toml`` in the root; every key is optional)::

    documents = ["README.md", "docs/*.md", "docs/internal/*.md"]
    required = ["README.md", "docs/internal/README.md"]

    [index]
    public_index = "README.md"
    public_docs = ["docs/*.md"]
    internal_index = "docs/internal/README.md"
    internal_docs = ["docs/internal/*.md"]

    [bilingual]          # off by default (one language); enabled = true checks NN-name.md + NN-name.ja.md twins
    enabled = true
    docs = "docs/[0-9][0-9]-*.md"
    nav_lines = 5        # the twin link must be in the first lines

    [internal_header]
    enabled = true
    fields = ["作成日", "更新日", "対象読者", "関連文書"]
    lines = 15

    [drawio]             # diagrams made in draw.io with an exported SVG; off for Mermaid-only projects
    enabled = false
    sources = "docs/diagrams"
    images = "docs/images"

    [trademark]          # off unless a name is set
    name = ""
    sign = "®"

    [forbidden]
    words = []

Usage:
  python3 check_docs.py [--root DIR] [--config FILE]

Exit code 0 when every check passes, 1 otherwise. Needs Python 3.11 or later (``tomllib``).
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

FENCE = re.compile(r"^[ \t]*```.*?^[ \t]*```", re.MULTILINE | re.DOTALL)
MARKDOWN_TARGET = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_TARGET = re.compile(r'(?:src|srcset|href)="([^"]+)"')
EXTERNAL = ("http://", "https://", "mailto:", "#", "//")
MERMAID = re.compile(r"^[ \t]*```mermaid[^\n]*\n(.*?)^[ \t]*```", re.MULTILINE | re.DOTALL)
RESERVED = "graph|end|subgraph|style|class|flowchart|linkStyle|classDef|call|href|interpolate|click"
RESERVED_SOURCE = re.compile(r"\b(" + RESERVED + r")[ \t]*(?:\[|\(|\{|--|-\.|==)")
RESERVED_TARGET = re.compile(r"(?:-->|---|-\.->|==>)[ \t]*(" + RESERVED + r")\b")


@dataclass
class Config:
    """Settings read from the TOML config, with defaults."""

    documents: list[str] = field(default_factory=lambda: ["README.md", "docs/*.md", "docs/internal/*.md"])
    required: list[str] = field(default_factory=list)
    public_index: str = "README.md"
    public_docs: list[str] = field(default_factory=lambda: ["docs/*.md"])
    internal_index: str = "docs/internal/README.md"
    internal_docs: list[str] = field(default_factory=lambda: ["docs/internal/*.md"])
    index_enabled: bool = True
    bilingual: bool = False
    bilingual_docs: str = "docs/[0-9][0-9]-*.md"
    nav_lines: int = 5
    header: bool = True
    header_fields: list[str] = field(default_factory=lambda: ["作成日", "更新日", "対象読者", "関連文書"])
    header_lines: int = 15
    drawio: bool = False
    drawio_sources: str = "docs/diagrams"
    drawio_images: str = "docs/images"
    trademark_name: str = ""
    trademark_sign: str = "®"
    forbidden: list[str] = field(default_factory=list)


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
    config.documents = list(data.get("documents", config.documents))
    config.required = list(data.get("required", config.required))
    index = data.get("index", {})
    config.index_enabled = index.get("enabled", True)
    config.public_index = index.get("public_index", config.public_index)
    config.public_docs = list(index.get("public_docs", config.public_docs))
    config.internal_index = index.get("internal_index", config.internal_index)
    config.internal_docs = list(index.get("internal_docs", config.internal_docs))
    bilingual = data.get("bilingual", {})
    config.bilingual = bilingual.get("enabled", False)
    config.bilingual_docs = bilingual.get("docs", config.bilingual_docs)
    config.nav_lines = bilingual.get("nav_lines", config.nav_lines)
    header = data.get("internal_header", {})
    config.header = header.get("enabled", True)
    config.header_fields = list(header.get("fields", config.header_fields))
    config.header_lines = header.get("lines", config.header_lines)
    drawio = data.get("drawio", {})
    config.drawio = drawio.get("enabled", False)
    config.drawio_sources = drawio.get("sources", config.drawio_sources)
    config.drawio_images = drawio.get("images", config.drawio_images)
    trademark = data.get("trademark", {})
    config.trademark_name = trademark.get("name", "")
    config.trademark_sign = trademark.get("sign", "®")
    config.forbidden = list(data.get("forbidden", {}).get("words", []))
    return config


def glob_all(root: Path, patterns: list[str]) -> list[Path]:
    """Expand glob patterns under the root.

    Args:
        root: The project root.
        patterns: Glob patterns relative to the root.

    Returns:
        The matching files, sorted, without duplicates.
    """
    found: set[Path] = set()
    for pattern in patterns:
        found.update(path for path in root.glob(pattern) if path.is_file())
    return sorted(found)


def prose(text: str) -> str:
    """Remove fenced code blocks from Markdown.

    Args:
        text: The Markdown text.

    Returns:
        The text without fenced code.
    """
    return FENCE.sub("", text)


def local_targets(text: str) -> list[str]:
    """List the local link and image targets of a document, without fragments and queries.

    Args:
        text: The Markdown text.

    Returns:
        The targets in order.
    """
    body = prose(text)
    targets = MARKDOWN_TARGET.findall(body) + HTML_TARGET.findall(body)
    result = []
    for target in targets:
        if target.startswith(EXTERNAL) or ":" in target.split("/")[0]:
            continue
        result.append(target.split("#")[0].split("?")[0])
    return [target for target in result if target]


def broken_links(path: Path) -> list[str]:
    """Report the local targets of a document that do not exist.

    Args:
        path: The document.

    Returns:
        The missing targets.
    """
    return [target for target in local_targets(path.read_text(encoding="utf-8")) if not (path.parent / target).exists()]


def reserved_mermaid_ids(text: str) -> list[str]:
    """Report reserved words used as flowchart node IDs in mermaid blocks.

    Args:
        text: The Markdown text.

    Returns:
        The reserved words found.
    """
    bad: list[str] = []
    for diagram in MERMAID.findall(text):
        bare = re.sub(r'"[^"]*"', '""', diagram)
        bare = re.sub(r"\|[^|\n]*\|", "", bare)  # edge labels
        body = re.sub(r"\[[^\]\n]*\]|\([^)\n]*\)|\{[^}\n]*\}", "[]", bare)  # node labels
        bad += RESERVED_SOURCE.findall(body) + RESERVED_TARGET.findall(body)
    return bad


def missing_header_fields(text: str, fields: list[str], lines: int) -> list[str]:
    """Report the header fields missing from the top of an internal document.

    Args:
        text: The Markdown text.
        fields: The field names, such as 作成日.
        lines: How many lines from the top to search.

    Returns:
        The missing field names.
    """
    top = "\n".join(text.splitlines()[:lines])
    return [name for name in fields if not re.search(rf"^\s*[-*]\s*{re.escape(name)}\s*[:：]", top, re.MULTILINE)]


def twin_of(path: Path) -> Path:
    """Return the other-language twin of a public document.

    Args:
        path: ``NN-name.md`` or ``NN-name.ja.md``.

    Returns:
        The twin path.
    """
    if path.name.endswith(".ja.md"):
        return path.with_name(path.name[: -len(".ja.md")] + ".md")
    return path.with_name(path.name[: -len(".md")] + ".ja.md")


def trademark_problem(text: str, name: str, sign: str) -> str | None:
    """Check that the first mention of the product name carries the sign.

    Args:
        text: The Markdown text.
        name: The product name.
        sign: The sign, such as ®.

    Returns:
        None when fine or when the name is not mentioned, otherwise the text around the first mention.
    """
    body = prose(text)
    index = body.find(name)
    if index < 0 or body[index + len(name):].startswith(sign):
        return None
    return body[index:index + len(name) + 20].replace("\n", " ")


def run_checks(root: Path, config: Config) -> list[str]:
    """Run every enabled check.

    Args:
        root: The project root.
        config: The settings.

    Returns:
        The problems, one line each.
    """
    problems: list[str] = []
    documents = glob_all(root, config.documents)

    def rel(path: Path) -> str:
        """Show a path relative to the root.

        Args:
            path: The path.

        Returns:
            The relative POSIX path.
        """
        return path.relative_to(root).as_posix()

    problems += [f"missing required file: {name}" for name in config.required if not (root / name).is_file()]
    for path in documents:
        text = path.read_text(encoding="utf-8")
        problems += [f"{rel(path)}: broken link or image: {target}" for target in broken_links(path)]
        problems += [f"{rel(path)}: mermaid node ID is a reserved word: {word}" for word in reserved_mermaid_ids(text)]
        if config.trademark_name:
            found = trademark_problem(text, config.trademark_name, config.trademark_sign)
            if found:
                problems.append(f"{rel(path)}: first '{config.trademark_name}' lacks '{config.trademark_sign}': {found}")
        problems += [f"{rel(path)}: forbidden word: {word}" for word in config.forbidden if word in text]

    if config.index_enabled:
        for index_name, patterns in ((config.public_index, config.public_docs), (config.internal_index, config.internal_docs)):
            index = root / index_name
            if not index.is_file():
                continue
            listed = {(index.parent / target).resolve() for target in local_targets(index.read_text(encoding="utf-8"))}
            for path in glob_all(root, patterns):
                if path.resolve() == index.resolve() or path.resolve() in listed:
                    continue
                if path.name.endswith(".ja.md") and twin_of(path).resolve() in listed:
                    continue  # the language twin of a listed document is reached through its navigation line
                problems.append(f"{rel(path)}: not linked from {index_name}")
        internal = root / config.internal_index
        public = root / config.public_index
        if internal.is_file() and public.is_file():
            listed = {(public.parent / t).resolve() for t in local_targets(public.read_text(encoding="utf-8"))}
            if internal.resolve() not in listed:
                problems.append(f"{config.internal_index}: not linked from {config.public_index}")

    if config.bilingual:
        for path in glob_all(root, [config.bilingual_docs]):
            twin = twin_of(path)
            if not twin.is_file():
                problems.append(f"{rel(path)}: no language twin {twin.name}")
                continue
            top = "\n".join(path.read_text(encoding="utf-8").splitlines()[: config.nav_lines])
            if f"({twin.name}" not in top:
                problems.append(f"{rel(path)}: no link to {twin.name} in the first {config.nav_lines} lines")

    if config.header:
        index = (root / config.internal_index).resolve()
        for path in glob_all(root, config.internal_docs):
            if path.resolve() == index:
                continue
            missing = missing_header_fields(path.read_text(encoding="utf-8"), config.header_fields, config.header_lines)
            if missing:
                problems.append(f"{rel(path)}: header lacks {', '.join(missing)}")

    if config.drawio:
        for source in sorted((root / config.drawio_sources).glob("*.drawio")):
            svg = root / config.drawio_images / f"{source.stem}.svg"
            if not svg.is_file():
                problems.append(f"{rel(source)}: no exported {config.drawio_images}/{source.stem}.svg")
    return problems


def main(argv: list[str] | None = None) -> int:
    """Run the command line.

    Args:
        argv: Command-line arguments without the program name.

    Returns:
        0 when every check passes, 1 otherwise.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="project root (default: current directory)")
    parser.add_argument("--config", type=Path, help="TOML config (default: <root>/docs-check.toml when present)")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    problems = run_checks(root, load_config(args.config or root / "docs-check.toml"))
    for problem in problems:
        print(problem)
    if problems:
        print(f"{len(problems)} problem(s).")
        return 1
    print("Docs check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
