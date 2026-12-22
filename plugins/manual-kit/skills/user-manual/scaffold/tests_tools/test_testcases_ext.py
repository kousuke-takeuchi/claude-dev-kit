from pathlib import Path

from sphinx.cmd.build import build_main

TOOLS = Path(__file__).resolve().parent.parent / "tools"

CASE = """\
---
id: {id}
title: {title}
objective: 目的
priority: medium
platforms: [windows, macos]
howto: {howto}
---
# Setup
前提

# Test
## Step
操作 1
## Expect
結果 1
"""


def make_project(tmp_path: Path, cases: dict[str, str]) -> tuple[Path, Path]:
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(
        f"import sys\nsys.path.insert(0, {str(TOOLS)!r})\n"
        "project = 'p'\nlanguage = 'ja'\n"
        "extensions = ['myst_parser', 'testcases']\n"
        "testcases_dir = '../cases'\n",
        encoding="utf-8",
    )
    (src / "index.md").write_text("# Top\n\n```{toctree}\nhowto\ntests\n```\n", encoding="utf-8")
    (src / "howto.md").write_text("# エクスポート手順\n\n本文\n", encoding="utf-8")
    (src / "tests.md").write_text("# テスト\n\n```{testcases}\n```\n", encoding="utf-8")
    cases_dir = tmp_path / "cases"
    cases_dir.mkdir()
    for name, text in cases.items():
        (cases_dir / name).write_text(text, encoding="utf-8")
    return src, tmp_path / "out"


def build(src: Path, out: Path) -> tuple[int, str]:
    warnings = out.parent / "warnings.txt"
    code = build_main(["-E", "-W", "-q", "-w", str(warnings), "-b", "html", str(src), str(out)])
    return code, warnings.read_text(encoding="utf-8") if warnings.exists() else ""


def test_renders_cases(tmp_path):
    src, out = make_project(
        tmp_path, {"TC-A-001.md": CASE.format(id="TC-A-001", title="タイトル", howto="howto")}
    )
    code, warnings = build(src, out)
    assert code == 0, warnings
    html = (out / "tests.html").read_text(encoding="utf-8")
    assert 'class="tc-page"' in html
    assert 'id="tc-platform"' in html
    assert 'id="TC-A-001"' in html
    assert 'data-platforms="windows macos"' in html
    assert 'name="result-TC-A-001" value="na" checked' in html
    assert 'id="tc-title-TC-A-001"' in html
    assert (
        '<fieldset class="tc-result" aria-labelledby="tc-result-label-TC-A-001 tc-title-TC-A-001">'
        '<legend id="tc-result-label-TC-A-001">結果</legend>'
    ) in html
    assert '<span id="tc-memo-label-TC-A-001">メモ</span>' in html
    assert 'class="tc-memo" rows="3" aria-labelledby="tc-memo-label-TC-A-001 tc-title-TC-A-001"' in html
    assert 'class="tc-memo"' in html and 'class="tc-memo-print"' in html
    assert 'href="howto.html"' in html
    assert "エクスポート手順" in html
    assert "testkit.js" in html and "testkit.css" in html


def test_escapes_html_in_case_text(tmp_path):
    src, out = make_project(
        tmp_path,
        {"TC-A-001.md": CASE.format(id="TC-A-001", title="<b>A & B</b>", howto="howto")},
    )
    code, warnings = build(src, out)
    assert code == 0, warnings
    html = (out / "tests.html").read_text(encoding="utf-8")
    assert "&lt;b&gt;A &amp; B&lt;/b&gt;" in html
    assert "<b>A & B</b>" not in html


def test_missing_howto_fails_build(tmp_path):
    src, out = make_project(
        tmp_path, {"TC-A-001.md": CASE.format(id="TC-A-001", title="t", howto="no-such-page")}
    )
    code, warnings = build(src, out)
    assert code != 0
    assert "no-such-page" in warnings
    assert "TC-A-001.md" in warnings


def test_bad_case_fails_build_with_filename(tmp_path):
    bad = CASE.format(id="TC-A-001", title="t", howto="howto").replace("priority: medium", "priority: x")
    src, out = make_project(tmp_path, {"TC-A-001.md": bad})
    code, warnings = build(src, out)
    assert code != 0
    assert "TC-A-001.md" in warnings
