---
name: design-in-opendesign
description: Use before building or changing any screen, dialog, menu or UI component - every UI design is made first in OpenDesign (the open-design MCP tools), kept in git under design/opendesign/, and approved by the human before frontend code is planned or written; implementers then build from that design.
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
   shows, the roles and the device sizes (PC, tablet, phone) into it.
3. **Design.** Work in the project's OpenDesign project (`list_projects`, or `create_project` once per product).
   Generate with `start_run` and poll `get_run`, or edit files directly with `write_file`. Read existing screens with
   `get_artifact` (it returns the entry file and its CSS and assets together) before changing them.
4. **Keep it in git.** Copy the OpenDesign project files into the repository in the same commit as the decision:

   ```
   design/opendesign/          (or docs/design/opendesign/)
     index.html                list of all screens with links
     tokens.css                colors, type, spacing as CSS variables
     screens/<code>.html       one file per screen; <code>-sp.html for the phone layout
     <feature>/                optional: one folder per sub-project, with its own index.html
     assets/                   images and icons the screens use
   ```

   Document in the repository how to sync the OpenDesign project folder and `design/opendesign/` (for example one
   `rsync` command in `docs/internal/README.md`), so either side can be restored from the other.
5. **Approve.** Show the screens (the run's preview, or a screenshot of `index.html`) and ask the human to approve.
   Record the approval and open questions in the spec's decision log.
6. **Plan and implement.** Plan the frontend tasks only after approval. Each implementer brief names the screen files
   to follow. Implementers match the structure, sizes, labels and tokens of the design; they do not invent layout.

## Rules

- The design is the source of truth for the look. When implementation needs a change, change the design first,
  then the code.
- Take tokens (colors, spacing, fonts) from `tokens.css`; do not hard-code new values in the frontend.
- Screen wording follows the project's writing rules (Japanese: `ja-help-writing`) and uses the usual terms of the field.
- Finish all screens of a stage to the design before fine visual polish; the human gives detailed polish
  instructions after testing the finished screens.
- Never put real people's data into mockups (see `no-real-data`). Never reuse other companies' logos or images.
- Older design files from other tools (for example `.pen`) stay as a read-only archive unless the human asks to migrate them.
