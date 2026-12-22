"""Tests for check_docstrings.py and check_test_coverage.py."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import check_docstrings  # noqa: E402
import check_test_coverage  # noqa: E402

GOOD = '''"""Module."""


def add(a, b):
    """Add.

    Args:
        a: First.
        b: Second.

    Returns:
        The sum.
    """
    return a + b
'''

BAD = '''def _helper(x):
    return x


class Thing:
    def run(self, request, value):
        """Run without Args."""
        return value
'''


def _package(tmp_path: Path, source: str) -> Path:
    pkg = tmp_path / "src" / "app" / "core"
    (pkg / "tests").mkdir(parents=True)
    (pkg / "__init__.py").write_text('"""Package."""\n', encoding="utf-8")
    (pkg / "logic.py").write_text(source, encoding="utf-8")
    (tmp_path / "scope.txt").write_text("app.core  # finished\n", encoding="utf-8")
    return pkg


def test_docstrings_pass_for_a_good_package(tmp_path):
    _package(tmp_path, GOOD)
    argv = ["--src", str(tmp_path / "src"), "--scope", str(tmp_path / "scope.txt")]
    assert check_docstrings.main(argv) == 0


def test_docstrings_report_each_problem(tmp_path, capsys):
    _package(tmp_path, BAD)
    argv = ["--src", str(tmp_path / "src"), "--scope", str(tmp_path / "scope.txt"), "--exempt", "request"]
    assert check_docstrings.main(argv) == 1
    out = capsys.readouterr().out
    assert "missing module docstring" in out
    assert "missing docstring: _helper" in out
    assert "missing docstring: Thing" in out
    assert "missing Args: section: Thing.run" in out


def test_coverage_reports_unexecuted_and_unreferenced(tmp_path, capsys):
    pkg = _package(tmp_path, GOOD)
    report = tmp_path / "coverage.json"
    report.write_text(json.dumps({"files": {"app/core/logic.py": {"executed_lines": []}}}), encoding="utf-8")
    argv = ["--coverage", str(report), "--src", str(tmp_path / "src"), "--scope", str(tmp_path / "scope.txt")]
    assert check_test_coverage.main(argv) == 1
    out = capsys.readouterr().out
    assert "not executed by tests: app.core.logic.add" in out
    assert "not referenced in app/core/tests: app.core.logic.add" in out
    (pkg / "tests" / "test_unit_logic.py").write_text("from app.core.logic import add\n", encoding="utf-8")
    report.write_text(json.dumps({"files": {"app/core/logic.py": {"executed_lines": [14]}}}), encoding="utf-8")
    assert check_test_coverage.main(argv) == 0


def test_allowed_and_scope_files(tmp_path):
    allowed = tmp_path / "allowed.txt"
    allowed.write_text("app.x.hook  # body is a docstring only\n", encoding="utf-8")
    assert check_test_coverage.read_allowed(allowed) == {"app.x.hook": "body is a docstring only"}
    scope = tmp_path / "scope.txt"
    scope.write_text("# comment\napp.a\napp/b/\n", encoding="utf-8")
    assert check_test_coverage.read_scope(scope) == ["app/a", "app/b"]


def test_ruff_ignores_are_reported(tmp_path):
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text('[tool.ruff.lint.per-file-ignores]\n"app/core/*" = ["D100"]\n"**/tests/**" = ["D"]\n', encoding="utf-8")
    assert check_test_coverage.ignored_scope_packages(["app/core", "app/other"], pyproject) == ["app/core"]
