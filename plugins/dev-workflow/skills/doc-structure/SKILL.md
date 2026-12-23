---
name: doc-structure
description: Use when creating, editing, moving or reviewing project documentation (README, docs/, docs/internal/, design specs, plans, diagrams, screenshots, GIFs) - sets where each kind of document goes, numbered public chapters, the README template and internal index, the internal header, the document language (one language only, settable per kind of document: readme, docs, internal, spec, plan, research, manual), diagrams (Mermaid, or draw.io + exported SVG), when screenshots are retaken, and runs check_docs.py.
---

# Document structure

## First, read the project's choices

### Language

Every document is written in one language only: the document language of the kit settings (the session-start
line `Document language:`; default: the reply language). Do not write a copy in another language.

- The language can differ per kind of document. The kit setting `doclanguages` names the kinds that differ:

  | Kind | Documents |
  |---|---|
  | `readme` | `README.md` |
  | `docs` | Public chapters `docs/NN-name.md` |
  | `internal` | Developer docs `docs/internal/` |
  | `spec` | Design specs `docs/superpowers/specs/` |
  | `plan` | Implementation plans `docs/superpowers/plans/` |
  | `research` | Research reports `docs/superpowers/research/` |
  | `manual` | End-user manual `manual/` and its test cases |

  For example `{"doclanguage": "Japanese", "doclanguages": {"plan": "English"}}` in `.claude/claude-dev-kit.json`
  (see `kit-settings`). A language rule in the project's `CLAUDE.md` wins over the settings.
- Two languages side by side (`NN-name.md` and `NN-name.ja.md` twins) are only for a project that asks for them
  in its `CLAUDE.md` and sets `[bilingual] enabled = true` in `docs-check.toml`.
- Replies to the human stay in the reply language, whatever the document language is.

### Other choices

Each project fixes these in its `CLAUDE.md` (or in `docs-check.toml`). Follow them. When a project has none yet,
ask the human once, write the answer into `CLAUDE.md`, and set up `docs-check.toml`.

| Choice | Option A | Option B |
|---|---|---|
| Diagrams | Mermaid in the Markdown | draw.io: source `docs/diagrams/<name>.drawio`, exported `docs/images/<name>.svg`. Mermaid only for diagrams that follow mechanically from code (dependency graphs, flows) |
| Screenshots retaken | In the same commit as the screen change (screens taken from a local or sample app) | In the next commit, after the change is deployed (screens taken from a shared dev environment); old images stay until then |

## Docs are part of the work

- Build `README.md` and `docs/` together with the implementation. Every plan that adds a component includes the
  doc tasks (a `docs/internal/` page with diagrams and code samples, index entries, public chapters if users see it).
  Work without its docs is not complete.
- Developer docs are thorough but not wordy: diagrams, tables and short code samples carry the content; prose stays short.
- Research results, option comparisons and decisions go into the repository as they happen
  (`docs/superpowers/research/`, and a decision log in the spec), not only into the chat. See `research-before-design`.

## Where things go

| Kind | Place |
|---|---|
| Front page and table of contents | `README.md`, written from `templates/README.md` (links every public chapter and `docs/internal/README.md`) |
| Public chapters | `docs/NN-name.md`, numbered in reading order: `01-overview`, `02-getting-started`, ..., leave gaps (`10-api`, `80-roadmap`, `90-specification`) |
| Developer docs | `docs/internal/<name>.md`, indexed by `docs/internal/README.md` |
| Design specs | `docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md` |
| Implementation plans | `docs/superpowers/plans/YYYY-MM-DD-<topic>.md` |
| Research reports | `docs/superpowers/research/YYYY-MM-DD-<topic>.md` |
| Diagram sources (draw.io option) | `docs/diagrams/*.drawio` |
| Images, SVG, GIF | `docs/images/` |
| Screen how-to for end users | `manual/` (see the `manual-kit` plugin), never `docs/` |
| Generated specification | `docs/90-specification(.ja).md` (see `test-as-spec`) |

## How to write

- Keep documents short. Before writing prose, check whether a diagram, a screenshot or a GIF can show it. Prefer
  numbered lists and tables to paragraphs.
- One document, one purpose. Split long documents and link them.
- Japanese text follows the `ja-help-writing` rules (manual-kit plugin), also in developer docs.
- Public chapters of a two-language project start with a navigation line: the twin and the previous and next chapters.

  ```markdown
  # Getting started

  **日本語: [02-getting-started.ja.md](02-getting-started.ja.md)** | ← [Overview](01-overview.md) | [API](10-api.md) →
  ```

  Change both languages in the same commit.
- Developer docs start with this header (the field names are checked):

  ```markdown
  # <題名>

  - 作成日: YYYY-MM-DD
  - 更新日: YYYY-MM-DD
  - 対象読者: <読む人>
  - 関連文書: [<名前>](<リンク>)
  ```

- Every new document is added to its index (`README.md` or `docs/internal/README.md`) in the same commit.
- Specs record what was decided and why; a closing section records decisions made during implementation.

## README

Start a new `README.md` from `templates/README.md` and write it in the document language (kind `readme`).
The template follows what widely used repositories share (`references/readme-structure.md`).

| Part | Rule |
|---|---|
| First screen | Logo or name, one sentence that says what it is and for whom, at most three badges, a row of links |
| Picture | One screenshot, demo GIF or diagram above the first body heading |
| Features | Short bullets; each says what the reader gains |
| Quick start | Requirements, one install command, one run command, and what appears when it worked |
| Documentation | A table linking every public chapter and `docs/internal/README.md` (this is the table of contents `check_docs.py` checks) |
| End | Contributing, then License |

Keep it short: reference material goes to `docs/`. Delete template sections that do not apply; do not leave placeholders.

## Diagrams, screenshots and GIFs

- Mermaid: never use a reserved word (`end`, `graph`, `subgraph`, `style`, `class`, `click`, ...) as a node ID.
  One such ID stops the whole diagram from rendering.
- draw.io: after changing a diagram, export the SVG again and commit the `.drawio` and the `.svg` together.
  List each image and its source and tool in a table in `docs/internal/README.md`.
- Screenshots of the app are taken by a script (for example `manual_shots.py` from the `manual-screenshots` skill),
  never by hand, so they can be retaken.
- GIFs from video: 10 fps, about 6 s, 270 px wide for portrait and 640 px for landscape, under 3 MB each:

  ```bash
  ffmpeg -y -loglevel error -ss <start> -t 6 -i <video> \
    -vf "fps=10,scale=640:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=bayer:bayer_scale=5" \
    docs/images/<name>.gif
  ```

## Check it

`scripts/check_docs.py` (this skill) checks: local links and images resolve, Mermaid node IDs, required files,
every document is in its index, language twins and their navigation link (only when switched on), the internal header, draw.io sources
have an exported SVG, an optional trademark rule (the first mention of a product name carries ® or ™), and
optional forbidden words (removed screens, old commands).

1. Copy `scripts/check_docs.py` into the project's `scripts/`.
2. Copy `docs-check.example.toml` to `docs-check.toml` and set the choices above.
3. Run `python3 scripts/check_docs.py` and put it in CI (or in `check-all.sh`, see `local-ci`).

Fix the documents, not the checker. Switch a check off only when the project's choice says so.
