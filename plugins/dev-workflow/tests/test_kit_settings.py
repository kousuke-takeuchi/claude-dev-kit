import importlib.util
import json
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "kit_settings", Path(__file__).resolve().parents[1] / "scripts" / "kit_settings.py"
)
ks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ks)


def test_defaults(tmp_path):
    s = ks.load({}, tmp_path)
    assert s["language"] == "Japanese"
    assert ks.disabled_rules(s) == []
    assert "180 s" in ks.session_text(s)
    assert "ask before every push" in ks.session_text(s)


def test_autopush_on_pushes_without_asking(tmp_path):
    s = ks.load({"CLAUDE_PLUGIN_OPTION_AUTOPUSH": "true"}, tmp_path)
    assert "without asking" in ks.session_text(s)


def test_option_then_project_file_wins(tmp_path):
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "claude-dev-kit.json").write_text(
        json.dumps({"language": "English", "disabled": ["test-as-spec", "dev-workflow:Backend-API-Rules"],
                    "fullbudget": 600, "autopush": False}),
        encoding="utf-8",
    )
    env = {"CLAUDE_PLUGIN_OPTION_LANGUAGE": "Spanish", "CLAUDE_PLUGIN_OPTION_REVIEWER": "sonnet"}
    s = ks.load(env, tmp_path)
    assert s["language"] == "English"
    assert s["reviewer"] == "sonnet"
    assert ks.disabled_rules(s) == ["backend-api-rules", "test-as-spec"]
    text = ks.session_text(s)
    assert "600 s" in text and "ask before every push" in text
    assert "Switched-off claude-dev-kit rules: backend-api-rules, test-as-spec" in text


def test_bad_values_fall_back(tmp_path):
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "claude-dev-kit.json").write_text("{not json", encoding="utf-8")
    env = {"CLAUDE_PLUGIN_OPTION_LANGUAGE": "x" * 80, "CLAUDE_PLUGIN_OPTION_FULLBUDGET": "-5",
           "CLAUDE_PLUGIN_OPTION_QUICKBUDGET": "abc"}
    s = ks.load(env, tmp_path)
    assert s["language"] == "Japanese"
    assert s["fullbudget"] == "180" and s["quickbudget"] == "30"


def test_unsafe_characters_removed(tmp_path):
    s = ks.load({"CLAUDE_PLUGIN_OPTION_LANGUAGE": '日本語"\n`$x'}, tmp_path)
    assert s["language"] == "日本語x"
