---
name: design-in-opendesign
description: Use before building or changing any screen, dialog, menu or UI component, and when writing or refining a design prompt - every UI design is made first in OpenDesign (the open-design MCP tools) from an aesthetic direction and named references, refined one design dimension per round, kept in git under design/opendesign/ with its design system file (DESIGN.md), and approved by the human before frontend code is planned or written; implementers then build from that design.
---

# Design screens in OpenDesign first

No frontend screen is planned or implemented before its design exists in OpenDesign and the human has approved it.
This applies to new screens and to changes of existing ones, including dialogs, menus and small parts.

## Flow

```mermaid
flowchart LR
  R[Research references] --> B[Brief]
  B --> D[Design in OpenDesign]
  D --> G[Copy into design/opendesign/]
  G --> A{Human approves}
  A -->|changes| D
  A -->|approved| P[Plan frontend tasks]
  P --> I[Implement from the design]
```

1. **Research first.** Find reference screens in established apps of the same kind and show the per-screen table
   (see `research-before-design`). Never compose a screen from your own ideas or from the component library's defaults.
2. **Brief.** For a new design, collect the brief with the OpenDesign brief tools (`collect_brief`, then
   `confirm_brief`) unless the human asked to skip questions. Put the references, the screens, the data each screen
   shows, the roles and the device sizes (PC, tablet, phone) into it, and the aesthetic direction
   (see "Direct the look").
3. **Design.** Work in the project's OpenDesign project (`list_projects`, or `create_project` once per product).
   Generate with `start_run` and poll `get_run`, or edit files directly with `write_file`. Read existing screens with
   `get_artifact` (it returns the entry file and its CSS and assets together) before changing them.
   Design in rounds, not in one prompt (see "Work in rounds").
4. **Keep it in git.** Copy the OpenDesign project files into the repository in the same commit as the decision:

   ```
   design/opendesign/          (or docs/design/opendesign/)
     index.html                list of all screens with links
     DESIGN.md                 the design system in words: direction, references, type, color, motion, components
     tokens.css                colors, type, spacing as CSS variables
     screens/<code>.html       one file per screen; <code>-sp.html for the phone layout
     <feature>/                optional: one folder per sub-project, with its own index.html
     <feature>/SKILL.md        optional: how to build one reusable feature (for example a data table or a form)
     assets/                   images and icons the screens use
   ```

   Document in the repository how to sync the OpenDesign project folder and `design/opendesign/` (for example one
   `rsync` command in `docs/internal/README.md`), so either side can be restored from the other.
5. **Approve.** Show the screens (the run's preview, or a screenshot of `index.html`) and ask the human to approve.
   Record the approval and open questions in the spec's decision log.
6. **Plan and implement.** Plan the frontend tasks only after approval. Each implementer brief names the screen files
   to follow. Implementers match the structure, sizes, labels and tokens of the design; they do not invent layout.

## Direct the look

A prompt that only names the screen ("build a settings page") gives an average, generic result.
A prompt that fixes every pixel leaves the model nothing to design. State a direction and let the model choose inside it.

Put these five points into the brief and into every design prompt:

| Point | Write | Not |
|---|---|---|
| Purpose and audience | who uses the screen, for what, and what it must convey | "make a dashboard" |
| Tone | for example calm and editorial, or bold and high-contrast | "modern", "clean" |
| Font category | for example humanist sans for body, a distinctive display face for headings | "a better font" |
| Color family | for example warm neutrals with one vivid accent | a list of hex codes |
| Motion | for example restrained, quick exits, no bounce | "add animation" |

- Name the reference products of the per-screen table in the prompt ("closer to the density of <product>'s list
  screen"). A named reference moves the result away from the defaults faster than any adjective.
- Direction goes into prompts; exact values go into `tokens.css`. Do not dictate hex codes, pixel sizes or spacing
  in a prompt for a new look. Once the human approves a round, its values are fixed in `tokens.css`, and later
  prompts and the frontend refer to the tokens by name.
- An existing product already has its direction: read `DESIGN.md` and `tokens.css` first and keep to them.

## Work in rounds

- Plan three to five rounds per screen group. The first round sets the direction; the later rounds refine it.
  Do not present the first result as finished, and do not restart from zero when it is close.
- Change one dimension per prompt: typography, color, motion, background, or the reference. Say what to change
  and in which direction ("more type contrast: larger display headings, small-caps labels"), and keep the rest.
- Review each round against the direction and the references, not pixel by pixel. Pixel-level polish comes from
  the human after the screens are finished (see Rules).
- Split large work into stages that can each be reviewed: design system (`DESIGN.md`, `tokens.css`), then one key
  screen, then the remaining screens, then the phone layouts. In the implementation plan, split each frontend
  task the same way: types, then logic, then UI, then tests.

## Design system as files

A product with several screens keeps its design system in files the agent reads, not in repeated prompt text.

- `DESIGN.md` holds what `tokens.css` cannot say: the aesthetic direction (the five points), the reference
  products and what is taken from each, the type scale and its use, the color roles, the motion rules, and the
  components with their states. `tokens.css` holds the exact values. When one changes, change the other in the same commit.
- A feature used on several screens (for example a data table, a form layout, an empty state) gets a `SKILL.md`
  in its folder: when to use it, its parts and its states.
- Name `DESIGN.md`, `tokens.css` and the feature's `SKILL.md` in every design prompt and every implementer brief,
  so a new screen inherits the same type scale, colors and components.
- A single page or a throwaway prototype does not need `DESIGN.md`; write it when the second screen starts.

Source of this section and the two before it: OpenDesign,
[How to use Claude Code for frontend design](https://open-design.ai/ja/blog/how-to-use-claude-code-for-frontend-design/)
(read 2026-12-24). The article skips research, approval and token files; this skill keeps them.

## Rules

- The design is the source of truth for the look. When implementation needs a change, change the design first,
  then the code.
- Take tokens (colors, spacing, fonts) from `tokens.css`; do not hard-code new values in the frontend.
- A new token or component is added to `tokens.css` and `DESIGN.md` first, then used.
- Screen wording follows the project's writing rules (Japanese: `ja-help-writing`) and uses the usual terms of the field.
- Finish all screens of a stage to the design before fine visual polish; the human gives detailed polish
  instructions after testing the finished screens.
- Never put real people's data into mockups (see `no-real-data`). Never reuse other companies' logos or images.
- Older design files from other tools (for example `.pen`) stay as a read-only archive unless the human asks to migrate them.
