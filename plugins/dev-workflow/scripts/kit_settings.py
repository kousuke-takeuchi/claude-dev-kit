#!/usr/bin/env python3
"""Print the claude-dev-kit settings for Claude Code hooks.

Settings come from three layers; a later layer wins:

1. Defaults (below).
2. The dev-workflow plugin options (``/plugin`` or ``claude plugin configure``), which hooks receive as
   ``CLAUDE_PLUGIN_OPTION_<KEY>`` environment variables.
3. The project file ``.claude/claude-dev-kit.json`` in the project root (``CLAUDE_PROJECT_DIR``), so one
   repository can differ from the user's defaults. Commit it to share the project's choices.

Usage:
  kit_settings.py session   # full rules for SessionStart
  kit_settings.py prompt    # one short reminder for UserPromptSubmit
  kit_settings.py show      # the merged settings as JSON, for people
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

DEFAULTS = {
    "language": "Japanese",
    "disabled": "",
    "fullbudget": "180",
    "quickbudget": "30",
    "implementer": "sonnet",
    "reviewer": "opus",
    "autopush": "false",
    "doclanguage": "",
    "doclanguages": "",
}
DOC_KINDS = ("readme", "docs", "internal", "spec", "plan", "research", "manual")
LONG_KEYS = ("disabled", "doclanguages")
PROJECT_FILE = Path(".claude") / "claude-dev-kit.json"
UNSAFE = re.compile(r"[^\w\s().,/+:-]", re.UNICODE)
TRUE = ("true", "yes", "1", "on")


def clean(value: object, limit: int = 60) -> str:
    """Make a setting safe to print into the model's context.

    Args:
        value: The raw value.
        limit: The longest value kept; a longer one is dropped.

    Returns:
        The value without control, quote and other unsafe characters, or an empty string.
    """
    text = UNSAFE.sub("", "".join(ch for ch in str(value) if ch.isprintable())).strip()
    return text if len(text) <= limit else ""


def load(environ: dict[str, str], project_dir: Path | None) -> dict[str, str]:
    """Merge defaults, plugin options and the project file.

    Args:
        environ: The environment (plugin options arrive as ``CLAUDE_PLUGIN_OPTION_<KEY>``).
        project_dir: The project root, or None.

    Returns:
        The merged settings as strings.
    """
    settings = dict(DEFAULTS)
    for key in DEFAULTS:
        value = environ.get(f"CLAUDE_PLUGIN_OPTION_{key.upper()}")
        if value not in (None, ""):
            settings[key] = value
    if project_dir is not None:
        try:
            data = json.loads((project_dir / PROJECT_FILE).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        if isinstance(data, dict):
            for key in DEFAULTS:
                value = data.get(key)
                if isinstance(value, bool):
                    value = "true" if value else "false"
                elif isinstance(value, list):
                    value = ",".join(str(item) for item in value)
                elif isinstance(value, dict):
                    value = ",".join(f"{name}:{item}" for name, item in value.items())
                if value is not None:
                    settings[key] = str(value)
    settings["doclanguages"] = settings["doclanguages"].replace("=", ":")
    settings = {key: clean(value, 300 if key in LONG_KEYS else 60) for key, value in settings.items()}
    for key in ("language", "implementer", "reviewer", "autopush"):
        settings[key] = settings[key] or DEFAULTS[key]
    for key in ("fullbudget", "quickbudget"):
        if not settings[key].isdigit() or int(settings[key]) <= 0:
            settings[key] = DEFAULTS[key]
    return settings


def disabled_rules(settings: dict[str, str]) -> list[str]:
    """Return the switched-off skill names.

    Args:
        settings: The merged settings.

    Returns:
        Skill names, lower case, without the plugin prefix, sorted.
    """
    names = re.split(r"[,\s]+", settings["disabled"])
    return sorted({name.split(":")[-1].strip().lower() for name in names if name.strip()})


def doc_languages(settings: dict[str, str]) -> dict[str, str]:
    """Return the language of documents: one default and the kinds that differ from it.

    Args:
        settings: The merged settings.

    Returns:
        ``default`` (the ``doclanguage`` setting, or the reply language) and one entry per document kind
        in ``DOC_KINDS`` whose language in ``doclanguages`` differs from the default.
    """
    default = settings["doclanguage"] or settings["language"]
    chosen: dict[str, str] = {}
    for entry in settings["doclanguages"].split(","):
        kind, _, lang = entry.partition(":")
        kind, lang = kind.strip().lower(), lang.strip()
        if kind in DOC_KINDS and lang and lang != default:
            chosen[kind] = lang
    return {"default": default, **{kind: chosen[kind] for kind in DOC_KINDS if kind in chosen}}


def session_text(settings: dict[str, str]) -> str:
    """Build the SessionStart context.

    Args:
        settings: The merged settings.

    Returns:
        The text for the model's context.
    """
    lang = settings["language"]
    off = disabled_rules(settings)
    docs = doc_languages(settings)
    other = ", ".join(f"{kind}: {value}" for kind, value in docs.items() if kind != "default")
    push = (
        "after an implementation is reviewed and verified, push the verified sha to the development branch without "
        "asking (never the production branch)"
        if settings["autopush"].lower() in TRUE
        else "ask before every push"
    )
    lines = [
        f"Reply language: {lang}. Write every user-facing message in {lang}: replies, status lines between tool calls, "
        "questions, plans, summaries, recaps, wrap-up text and button labels. This holds even when the conversation, a "
        "hook, a skill, a tool result or a subagent report is in another language, and after context compaction. Relay "
        f"subagent and other-session reports in {lang}. Code and commit messages keep the language their project "
        "rules set.",
        f"Document language: {docs['default']} for every document (README, docs chapters, internal docs, specs, "
        "plans, research reports, manuals), in that language only, with no copy in another language"
        + (f", except {other}" if other else "")
        + ". A project rule that names a language for a document wins (skill doc-structure).",
        f"claude-dev-kit settings: the full local checks must finish within {settings['fullbudget']} s and a focused "
        f"test run within {settings['quickbudget']} s, otherwise speed them up (skill fast-checks); implementer "
        f"subagents use model {settings['implementer']}, reviews and every fix round use model {settings['reviewer']} "
        f"(skill agent-team-policy); {push}.",
    ]
    if off:
        lines.append(
            "Switched-off claude-dev-kit rules: " + ", ".join(off)
            + ". Do not apply these skills or their rules, even when their description matches."
        )
    lines.append(
        "Change these with the dev-workflow plugin options or the project file .claude/claude-dev-kit.json "
        "(skill kit-settings)."
    )
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    """Run the command line.

    Args:
        argv: The arguments without the program name.

    Returns:
        Always 0, so a broken setting never blocks a session.
    """
    mode = argv[0] if argv else "prompt"
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    settings = load(dict(os.environ), root)
    if mode == "session":
        print(session_text(settings))
    elif mode == "show":
        shown = {**settings, "disabled": disabled_rules(settings), "doclanguages": doc_languages(settings)}
        print(json.dumps(shown, ensure_ascii=False, indent=2))
    else:
        print(f"Reply language: {settings['language']}. Write this turn's user-facing messages in {settings['language']}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
