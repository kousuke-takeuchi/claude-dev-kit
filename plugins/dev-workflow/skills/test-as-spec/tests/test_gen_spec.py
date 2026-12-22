"""Tests for gen_spec.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import gen_spec  # noqa: E402


def _project(tmp_path: Path) -> Path:
    (tmp_path / "app" / "orders" / "tests").mkdir(parents=True)
    (tmp_path / "app" / "orders" / "tests" / "test_cancel.py").write_text(
        'def test_paid():\n    """A paid order cannot be cancelled.\n    支払い済みの注文は取り消せない。"""\n\n'
        'class TestX:\n    def test_two(self):\n        """Only English."""\n',
        encoding="utf-8",
    )
    (tmp_path / "web" / "src").mkdir(parents=True)
    (tmp_path / "web" / "src" / "pay.test.ts").write_text(
        '// ja: 合計が 0 円なら押せない\nit("disables pay at zero", () => {});\nit("no ja", () => {});\n',
        encoding="utf-8",
    )
    (tmp_path / "spec.toml").write_text(
        '[sources]\nstrip_prefixes = ["app/"]\n[sections]\n"orders" = ["Orders", "注文"]\n', encoding="utf-8"
    )
    return tmp_path


def test_collects_clauses_and_reports_missing(tmp_path):
    root = _project(tmp_path)
    config = gen_spec.load_config(root / "spec.toml")
    clauses, missing = gen_spec.collect(root, config)
    assert {(c.section, c.test_id) for c in clauses} == {("orders", "test_paid"), ("web", "disables pay at zero")}
    assert {m.test_id for m in missing} == {"TestX.test_two", "no ja"}


def test_write_then_check(tmp_path):
    root = _project(tmp_path)
    assert gen_spec.main(["--root", str(root)]) == 1  # missing clauses still fail
    text = (root / "docs" / "90-specification.ja.md").read_text(encoding="utf-8")
    assert "## 注文" in text and "支払い済みの注文は取り消せない。" in text
    (root / "app" / "orders" / "tests" / "test_cancel.py").write_text(
        'def test_paid():\n    """A paid order cannot be cancelled.\n    支払い済みの注文は取り消せない。"""\n', encoding="utf-8"
    )
    (root / "web" / "src" / "pay.test.ts").unlink()
    assert gen_spec.main(["--root", str(root), "--check"]) == 1  # stale
    assert gen_spec.main(["--root", str(root)]) == 0
    assert gen_spec.main(["--root", str(root), "--check"]) == 0


def test_check_pair():
    assert gen_spec.check_pair(["English.", "日本語。"]) is None
    assert gen_spec.check_pair(["日本語。", "日本語。"]) == "first line must be English"
    assert gen_spec.check_pair(["English."]) is not None


def test_section_of():
    assert gen_spec.section_of(Path("backend/shop/menu/tests/test_a.py"), ["backend/"]) == "shop.menu"
    assert gen_spec.section_of(Path("frontend/staff/src/x/a.test.ts"), []) == "frontend.staff"
    assert gen_spec.section_of(Path("test_top.py"), []) == "root"
