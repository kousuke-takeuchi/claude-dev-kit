# claude-dev-kit

**日本語: [README.ja.md](README.ja.md)**

Reusable [Claude Code](https://github.com/anthropics/claude-code) skills, collected from a long-running
multi-agent development project and generalized for any repository. It is a plugin marketplace with two plugins.

## Install

```text
/plugin marketplace add kousuke-takeuchi/claude-dev-kit
/plugin install dev-workflow@claude-dev-kit
/plugin install manual-kit@claude-dev-kit
```

Or from a shell: `claude plugin marketplace add kousuke-takeuchi/claude-dev-kit`, then
`claude plugin install dev-workflow@claude-dev-kit`.

## Plugins and skills

### dev-workflow

| Skill | Purpose |
|---|---|
| `test-as-spec` | Every test carries one English and one Japanese sentence; `gen_spec.py` builds bilingual spec documents and CI checks them |
| `docstring-rules` | Google-style docstrings everywhere and a unit test for every public symbol; `check_docstrings.py`, `check_test_coverage.py`, ruff settings |
| `doc-structure` | Where docs go (numbered chapters, README as contents, internal index and header, specs and plans), a README template drawn from popular repositories, one document language with a language per kind of document (spec, plan, manual, ...), diagram options (Mermaid or draw.io + SVG), screenshots and GIFs; `check_docs.py` checks links, images, Mermaid IDs, indexes, twins, headers and an optional trademark rule |
| `git-release-safety` | No AI trailers; `feature/` branches in worktrees with `--no-track` and explicit refspecs; one PR per change into main; push the verified sha; clean up merged worktrees without losing untracked secrets; human-gated production |
| `plugin-for-one-off-features` | Features for a single customer become opt-in plugins behind a feature flag |
| `agent-team-policy` | Main session researches and designs, Sonnet implements, Opus reviews and fixes; small changes done directly; design before screens; what to do after each stage |
| `local-ci` | `check-all.sh`: the CI checks in parallel lanes on your machine, with a PASS/FAIL/SKIP summary |
| `setup-project-rules` | Merge a project `CLAUDE.md` (and optionally global rules) from templates |
| `kit-settings` | Settings for the whole kit: reply language (default Japanese), switched-off rules, check time budgets, implementer and reviewer models, push without asking; per user (plugin options) or per project (`.claude/claude-dev-kit.json`) |
| `fast-checks` | Keep tests and builds within the time budget; measure, run in parallel and fix slow parts when they grow; never cut tests |
| `research-before-design` | Study the benchmark products and reference apps before specs and screens; per-screen reference table; record research and decisions in the repo |
| `design-in-opendesign` | Every screen is designed in OpenDesign first from an aesthetic direction and named references, refined one dimension per round, kept in git under `design/opendesign/` with its design system file (`DESIGN.md`), approved, then implemented from the design |
| `no-real-data` | Placeholders in samples and plans, nothing from confidential references in commits, grep before push |
| `backend-api-rules` | Service layer, error shape, permission and tenant-isolation tests per endpoint, OpenAPI diff in CI, concurrency tests, flags enforced in the API |

### Settings

| Key | Default | Meaning |
|---|---|---|
| `language` | `Japanese` | Language of every message to you |
| `doclanguage` | empty | Language of every document (README, docs, specs, plans, manuals). Empty: the same as `language`. One language only, no copy in another |
| `doclanguages` | empty | Kinds of document in another language, for example `spec=English, plan=English` (kinds: `readme`, `docs`, `internal`, `spec`, `plan`, `research`, `manual`) |
| `disabled` | empty | Skills to switch off, comma-separated (for example `test-as-spec, backend-api-rules`) |
| `fullbudget` | `180` | Seconds the whole local check may take |
| `quickbudget` | `30` | Seconds one focused test run may take |
| `implementer` | `sonnet` | Model of implementer subagents |
| `reviewer` | `opus` | Model of reviews and fix rounds |
| `autopush` | `false` | `true`: push the verified commit to the development branch after review without asking (never production). `false`: ask before every push |

For you, in every project: `/plugin` in Claude Code (dev-workflow options), or

```bash
echo '{"language": "English", "fullbudget": "300"}' | claude plugin configure dev-workflow@claude-dev-kit --values-stdin
```

For one project: commit `.claude/claude-dev-kit.json`, which wins over your options:

```json
{ "disabled": ["backend-api-rules"], "fullbudget": 300, "doclanguages": { "plan": "English" } }
```

Changes apply from the next session. The hooks need `python3`; without it only the language is applied.

### manual-kit

| Skill | Purpose |
|---|---|
| `user-manual` | Sphinx + MyST scaffold that builds an offline manual and a test-run page (testkit) from `TC-*.md` cases; page structure rules |
| `manual-screenshots` | Playwright screenshots from `shots.yaml` with numbered rectangle callouts that match the page's steps |
| `ja-help-writing` | Japanese writing rules for UI text, manuals and docs: how to choose terms, style, UI labels, ［］ notation, glossary template |

![Numbered callouts](plugins/manual-kit/skills/manual-screenshots/example/_images/example-form.png)

## Requirements

- Python 3.11+ for the scripts (`gen_spec.py` uses `tomllib`); Python 3.12 for the manual scaffold.
- `pyyaml` and `playwright` for screenshots; the pinned versions in `scaffold/requirements*.txt` for the manual.

## Recommended companions

These are separate projects with their own licenses. This repository does not include their code.

- [superpowers](https://github.com/obra/superpowers) (marketplace: `obra/superpowers-marketplace`):
  brainstorming, writing plans, subagent-driven development, code review. `agent-team-policy` assumes it.
- [caveman](https://github.com/JuliusBrussee/caveman): terse output mode to save tokens.
- [context-mode](https://github.com/mksglu/context-mode): keeps large tool output out of the context window.

## Development

```bash
python3 -m pip install pytest pyyaml sphinx==9.1.1 myst-parser==5.2.0 sphinx-design==0.8.0 furo==2025.12.19
python3 -m pytest plugins
claude plugin validate .
```

## License

[MIT](LICENSE). The manual scaffold's output bundles Sphinx, Furo, sphinx-basic-ng, sphinx-design and Pygments
assets (BSD-2-Clause and MIT); see `plugins/manual-kit/skills/user-manual/references/05-build-and-distribution.md`.
