---
name: agent-team-policy
description: Use when planning or running multi-step implementation work with subagents (subagent-driven development, plan execution, reviews and fix rounds), or when building new screens - sets which model implements and which reviews and fixes, requires an approved design before screen code, and defines what happens after each finished stage.
---

# Agent team policy

Works well with the `superpowers` plugin (`subagent-driven-development`, `writing-plans`,
`requesting-code-review`). This skill sets the policy; superpowers supplies the process.

## Who does what

| Role | Model |
|---|---|
| Research, investigation, design and spec writing | The main session (the strongest model available) |
| Implementer subagent | Sonnet (setting `implementer`) |
| Task review, scoped re-review, final review | Opus (setting `reviewer`) |
| Every fix round (also rounds that would normally resume the implementer) | Opus (setting `reviewer`) |

- Pass the model explicitly on every dispatch, from the kit settings (see `kit-settings`; defaults `model: "sonnet"`
  for implementers, `model: "opus"` otherwise).
- For a fix, dispatch a **fresh** Opus agent with the task brief, the implementer's report and the
  review findings. Do not resume the Sonnet implementer.
- Tell every subagent that commits: no `Co-Authored-By` or other AI trailer.
- Give each subagent a complete brief: goal, files, what is ruled out, what done looks like.
- Verify the final result yourself before reporting it; a subagent's report is not proof.

## Pick the process by size

| Size | Process |
|---|---|
| Small: the design fits in a few lines and touches an existing flow | The main session implements directly, runs the full checks once, then one Opus review of the branch |
| Large: a new feature across many files | Plan, Sonnet implementer per task, Opus review per task and a final Opus review |

- Batch related small gaps into one design, one implementation and one review.
- Subagents run focused tests only; the main session runs the full suite once per branch.
  Subagent round trips, not test time, are usually what makes work slow.

## Design before screens

- Every new or changed screen is designed first in OpenDesign and approved by the human before any frontend
  task is planned (see `design-in-opendesign`). Implementers work from that design.
- Build all screens of a stage to the design first. Fine visual polish (spacing, sizes, small style
  tweaks) waits until the screens exist; the human tests them and gives detailed instructions then.
  Do not spend extra rounds on pixel polish unless asked.

## After each finished stage

1. Run the full local checks (see `local-ci`).
2. Push the verified sha (see `git-release-safety`).
3. Make sure the dev environment is deployed (CI or by hand) and report the URLs and what to check.

## Running tests next to other agents

- Run the suite in parallel (`pytest -n auto` with pytest-xdist); each worker gets its own test DB.
- Two separate runs at once (two sessions, or a subagent and you) still share the default test
  database. Give an overlapping run its own database (for example its own `DATABASE_URL`), built from
  the test settings without printing credentials.
