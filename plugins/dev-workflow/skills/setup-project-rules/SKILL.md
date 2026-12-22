---
name: setup-project-rules
description: Use when starting a new project or adopting the dev-workflow rules in an existing one - writes or merges a project CLAUDE.md (tests as specification, docstrings, docs language, specs and plans, git) and optionally suggests global ~/.claude/CLAUDE.md rules, from templates, without overwriting what is already there.
---

# Set up the project rules

Templates in `templates/`:

| File | Goes to |
|---|---|
| `project-CLAUDE.md` | `<project>/CLAUDE.md` |
| `global-CLAUDE.md` | `~/.claude/CLAUDE.md` (the user's own file; only with their yes) |

## Steps

1. Read the existing `CLAUDE.md` (project) first. Never overwrite it: merge the template's sections
   that are missing, and show the diff.
2. Fill the placeholders in angle brackets (`<project name>`, `<backend dir>`, ...) from the code.
   Ask the human only for what the code cannot tell (for example the production branch name).
3. Delete sections that do not apply (for example the frontend lines in a backend-only project).
4. Set up the tools the rules mention, with the other skills of this plugin:
   - `test-as-spec`: copy `gen_spec.py`, generate the spec files.
   - `docstring-rules`: copy the checkers, write `reference_scope.txt`, configure ruff.
   - `local-ci`: copy `check-all.sh`.
5. For the global file, show the template and ask before writing to `~/.claude/CLAUDE.md`.
   It is personal: language, tone and git habits are the user's choice.
6. Commit the project files (no AI trailer).
