---
name: user-manual
description: Use when creating or extending an end-user manual (取扱説明書, help pages, how-to pages) and the manual test cases people run by hand from it - scaffolds a Sphinx + MyST manual that builds an offline HTML manual and a test-run page (testkit) from TC-*.md test cases, and sets the page structure rules.
---

# User manual and manual test kit

`scaffold/` is a complete, tested starting point (Sphinx 9, MyST, sphinx-design, Furo):

```
manual/              manual pages (MyST Markdown) and conf.py
  about/ tutorials/ how-to/ reference/ explanation/ troubleshooting/
  testkit.md         the test-run page (built only for testkit)
tests/cases/         test cases, one file each (TC-<AREA>-<NNN>.md)
tools/               build.py, testcases.py (Sphinx extension), testcases_core.py, ja_bigram.py, testkit_static/
tests_tools/         pytest for tools/
requirements*.txt    pinned versions
.textlintrc          textlint (JTF style) settings
```

`tools/build.py` makes two offline outputs in `dist/`, each a folder and a ZIP: `manual` for users and
`testkit` for testers (OK / NG / not run, notes, print to PDF; nothing is stored). External URLs in the
output fail the build, so it opens from `file://`. Details: `references/03-writing-manual.md`,
`references/04-test-cases.md`, `references/05-build-and-distribution.md` (Japanese).

## Adopt it in a project

1. Copy `scaffold/` into the project. Usual places: `manual/` stays `manual/`, `tools/` → `tools/manual/`,
   `tests_tools/` → `tools/manual/tests/`, `tests/cases/` → `tests/manual_cases/`. Fix the paths in
   `manual/conf.py` (`sys.path`, `testcases_dir`) and `tests_tools/conftest.py` to match.
2. Record the source in `tools/manual/README.md` ("copied from claude-dev-kit manual-kit <version>").
   The copied tools keep their own test style; exclude them from project-wide docstring and spec rules.
3. Set `project`, `html_title` and the platform keys in `manual/conf.py`.
4. Build: `python3.12 -m venv manual/.venv && manual/.venv/bin/pip install -r manual/requirements-dev.txt`,
   then `manual/.venv/bin/python tools/manual/build.py`. Run its tests in CI.
5. For screenshots use the `manual-screenshots` skill; for wording use `ja-help-writing`.

## Page structure rules

- One page, one goal. Start with the goal in one line, then the preconditions as a numbered list.
- Show the flow as a one-line chain (`テーブルを選ぶ → … → レシート`). Branching flows become a diagram
  rendered to SVG at build time (no CDN).
- Steps are a numbered list, one action per number.
- Screenshots carry rectangles and numbers that match the step numbers.
- Results go in a green box (`{admonition}` with class `result`); cautions in a red box (`warning`).
- End each page with links to the test cases that check it.
- Verify facts in the code. Write 「未確認」 where a fact could not be verified.
- Text short, lists over prose, pictures, diagrams and tables over text.

## Test cases

- One file per case: `TC-<AREA>-<NNN>.md`, file name equals `id`. Front matter: `id`, `title`, `objective`,
  `priority` (high/medium/low), `platforms`, optional `howto` (the manual page it tests).
- Body: `# Setup` (preconditions), then `# Test` with `## Step` / `## Expect` pairs, one action each.
- Write steps in the manual's wording with the screen labels as shown; expectations say what appears.
- Use fixed demo data names in preconditions (a seed command should create them), relative dates.

## Keeping it current

- When a feature is added or changed, update its manual page and test cases in the same commit.
- Retake screenshots after the change is deployed, in the next commit; until then keep the old images.
- A feature without a manual page yet: add the page next time it changes, or list it in the roadmap.
