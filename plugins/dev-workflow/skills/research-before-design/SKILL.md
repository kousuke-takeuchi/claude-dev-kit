---
name: research-before-design
description: Use before writing a feature spec, designing a screen, dialog or menu, or naming a UI feature - research the established products of the same field (benchmarks, reference apps, their help centers) first, copy proven structure and wording instead of inventing, and record sources and decisions in the repository.
---

# Research before you design

Specs and screens written from your own ideas miss the features real users expect and look AI-made.
Start from what established products of the same field do.

## Specs

1. List the benchmark products of the field (ask the human if unsure; two or three are enough).
2. Before writing the spec of a feature, read how those products do it: official help, manuals, docs, open-source code.
   Use WebSearch and WebFetch; do not rely on memory.
3. Put the source links into the spec. Mark anything only read about, not seen, as such.
4. Include the practical features the benchmarks have, or state why the product leaves them out.

## Screens (also dialogs, start screens, menus and small parts)

1. List the screens. For each one, find real reference screens in several apps of the same kind.
   "Same as our current app" and "the component library's default" are not references.
2. Show the human a table per screen and get it approved before drawing:

   | Screen | Reference (app, screen, URL) | What is taken | Why | Fit with our purpose | Not taken, and why |
   |---|---|---|---|---|---|

3. Take layout, density, component shapes and labels from the references. Copy the look and the wording,
   not the reference's domain concepts: keep only concepts the product has.
4. Name the approved references in the design prompt, with what is taken from each (see `design-in-opendesign`,
   "Direct the look"). A product name in a prompt does not replace the table: the table comes first.
5. Keep the product's own logo and name. Never reuse other companies' logos or image assets.
6. Record the sources and the origin of the wording in the project's design-reference document, in the same commit
   as the design.

## Words

- Name features with the terms usual in the field's apps (the majority term in their help centers). No coined words.
- Japanese text: see `ja-help-writing` (manual-kit plugin).

## Record research and decisions as they happen

- Any research result, option comparison or decision that affects later design goes into a document in the repository,
  not only into the chat. Do this during brainstorming too, before the spec is final.
- Research reports: `docs/superpowers/research/YYYY-MM-DD-<topic>.md`.
- Decisions: a decision log section in the spec (question, options, choice, reason, date). Update it each time the
  human answers a design question.
