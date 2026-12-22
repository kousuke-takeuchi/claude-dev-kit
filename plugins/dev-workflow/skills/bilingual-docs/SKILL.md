---
name: bilingual-docs
description: Use when creating, editing or reorganizing project documentation in a repository that keeps English-canonical user docs with Japanese copies (*.ja.md), numbered chapters, Japanese internal developer docs with a metadata header, and fixed places for design specs and implementation plans.
---

# Documentation layout and language rules

## Where things go

| Kind | Place | Language |
|---|---|---|
| User-facing docs (overview, getting started, API, roadmap, specification) | `docs/NN-name.md` + `docs/NN-name.ja.md` | English is canonical; Japanese copy next to it |
| Screen how-to for end users | `manual/` (see the `manual-kit` plugin) | Japanese is canonical |
| Developer docs | `docs/internal/` | Japanese |
| Design specs | `docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md` | project language |
| Implementation plans | `docs/superpowers/plans/YYYY-MM-DD-<topic>.md` | project language |
| Index of internal docs | `docs/internal/README.md` | Japanese |
| Generated spec | `docs/90-specification(.ja).md` (from `test-as-spec`) | both, generated |

## Rules for the bilingual user docs

- Number every chapter: `01-overview`, `02-getting-started`, `10-api`, `80-roadmap`, `90-specification`.
  Leave gaps so chapters can be inserted.
- A new chapter is created in both languages in the same commit. Change one, change the other in the same commit.
- Each chapter starts with a navigation line: a link to the other language and to the previous and next chapters.

  ```markdown
  # Getting started

  **日本語: [02-getting-started.ja.md](02-getting-started.ja.md)** | ← [Overview](01-overview.md) | [API](10-api.md) →
  ```

- Do not put screen how-to pages under `docs/`. They belong in the manual.

## Rules for internal developer docs

- Start each file with a header:

  ```markdown
  # <Title>

  - 作成日: YYYY-MM-DD
  - 更新日: YYYY-MM-DD
  - 対象読者: <who>
  - 関連文書: [<name>](<link>), ...
  ```

- Draw diagrams in Mermaid, not images.
- Short sentences, one idea per sentence, the same word for the same thing.
- Keep the index (`docs/internal/README.md`) and the development guide current when adding a document.

## Specs and plans

- Brainstorm, then write a design spec, then a plan, then implement. The spec records what was decided and why;
  a "changes made during implementation" section at the end records later decisions.
- Plans are split into tasks small enough for one subagent each (see `agent-team-policy`).
