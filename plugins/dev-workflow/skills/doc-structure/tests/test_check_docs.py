"""Tests for check_docs.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import check_docs as cd  # noqa: E402

HEADER = "# T\n\n- 作成日: 2026-01-01\n- 更新日: 2026-01-01\n- 対象読者: 開発者\n- 関連文書: なし\n"


def _write(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _good_project(root: Path) -> None:
    _write(root, "README.md", "[Overview](docs/01-overview.md) [Internal](docs/internal/README.md)\n")
    _write(root, "docs/01-overview.md", "# Overview\n\n**日本語: [01-overview.ja.md](01-overview.ja.md)**\n\n![a](images/a.svg)\n")
    _write(root, "docs/01-overview.ja.md", "# 概要\n\n**English: [01-overview.md](01-overview.md)**\n")
    _write(root, "docs/images/a.svg", "<svg/>")
    _write(root, "docs/internal/README.md", "[Arch](architecture.md)\n")
    _write(root, "docs/internal/architecture.md", HEADER + "\n```mermaid\nflowchart LR\n  start[end of day] -->|end| done\n```\n")


def test_a_good_project_passes(tmp_path):
    _good_project(tmp_path)
    _write(tmp_path, "README.md", "[Overview](docs/01-overview.md) [ja](docs/01-overview.ja.md) [Internal](docs/internal/README.md)\n")
    assert cd.run_checks(tmp_path, cd.Config(bilingual=True)) == []


def test_each_problem_is_reported(tmp_path):
    _good_project(tmp_path)
    _write(tmp_path, "docs/02-api.md", "# API\n\n[gone](missing.md)\n")
    _write(tmp_path, "docs/internal/notes.md", "# Notes\n\n```mermaid\nflowchart LR\n  a --> end\n  graph[x] --> b\n```\n")
    problems = "\n".join(cd.run_checks(tmp_path, cd.Config(bilingual=True)))
    assert "docs/02-api.md: broken link or image: missing.md" in problems
    assert "docs/02-api.md: no language twin 02-api.ja.md" in problems
    assert "docs/02-api.md: not linked from README.md" in problems
    assert "docs/internal/notes.md: not linked from docs/internal/README.md" in problems
    assert "docs/internal/notes.md: header lacks 作成日" in problems
    assert "reserved word: end" in problems and "reserved word: graph" in problems


def test_links_inside_code_and_external_links_are_ignored():
    text = "[x](https://example.com) [y](#top) [m](mailto:a@example.com)\n```\n[z](nowhere.md)\n```\n[w](a.md#part)\n"
    assert cd.local_targets(text) == ["a.md"]


def test_trademark_and_forbidden_words(tmp_path):
    _good_project(tmp_path)
    _write(tmp_path, "docs/internal/architecture.md", HEADER + "\nAcme® is used. Acme again. Run old-cli.\n")
    config = cd.Config(trademark_name="Acme", forbidden=["old-cli"])
    assert not any("lacks" in p for p in cd.run_checks(tmp_path, config))
    assert any("forbidden word: old-cli" in p for p in cd.run_checks(tmp_path, config))
    _write(tmp_path, "docs/internal/architecture.md", HEADER + "\nAcme is used.\n")
    assert any("first 'Acme' lacks '®'" in p for p in cd.run_checks(tmp_path, config))


def test_drawio_needs_an_exported_svg(tmp_path):
    _good_project(tmp_path)
    _write(tmp_path, "docs/diagrams/a.drawio", "<mxfile/>")
    _write(tmp_path, "docs/diagrams/b.drawio", "<mxfile/>")
    problems = cd.run_checks(tmp_path, cd.Config(drawio=True))
    assert problems == ["docs/diagrams/b.drawio: no exported docs/images/b.svg"]


def test_one_language_is_the_default(tmp_path):
    _write(tmp_path, "docs-check.toml", "[internal_header]\nenabled = false\n[index]\nenabled = false\n")
    _write(tmp_path, "docs/01-overview.md", "# 概要\n")
    assert cd.main(["--root", str(tmp_path)]) == 0


def test_twins_are_checked_when_bilingual_is_switched_on(tmp_path):
    _write(tmp_path, "docs-check.toml", "[bilingual]\nenabled = true\n[internal_header]\nenabled = false\n[index]\nenabled = false\n")
    _write(tmp_path, "docs/01-overview.md", "# Overview\n")
    assert cd.main(["--root", str(tmp_path)]) == 1


def test_twin_of():
    assert cd.twin_of(Path("docs/01-a.md")) == Path("docs/01-a.ja.md")
    assert cd.twin_of(Path("docs/01-a.ja.md")) == Path("docs/01-a.md")
