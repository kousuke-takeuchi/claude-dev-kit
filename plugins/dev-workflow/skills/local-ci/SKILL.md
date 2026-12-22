---
name: local-ci
description: Use when CI is unavailable or slow and the full set of checks must run on this machine before a push, or when setting up such a runner - check-all.sh runs backend, frontend and misc checks in parallel lanes and prints one PASS/FAIL/SKIP summary.
---

# Run the CI checks locally

`templates/check-all.sh` is a runner for the same checks as the CI workflow, in three parallel
lanes, with one log per check and a summary table at the end.

```
PASS    41s  backend-pytest
FAIL     3s  spec
SKIP     0s  terraform (terraform not installed)
total 95s
```

## Set it up

1. Copy `templates/check-all.sh` to `scripts/check-all.sh` and make it executable.
2. Edit the three lane functions (`backend_lane`, `frontend_lane`, `misc_lane`): one `step NAME COMMAND...` per CI check.
   Keep the list in the same order as the CI workflow, so a reader can compare them.
3. Give the backend its own test database (`DATABASE_URL` default in the script) so the run does not
   collide with other sessions' test runs.
4. Tools that may be missing (terraform, ansible-lint, ...) use `skip NAME REASON` when not installed.

## Use it

```bash
scripts/check-all.sh          # every check
scripts/check-all.sh --fast   # skip coverage, slow suites and reference builds
```

- Run it before every push when CI cannot run, and before saying the work is done.
- It warns when the total exceeds `CHECK_BUDGET` seconds (set it to the kit setting `fullbudget`). Over budget,
  follow `fast-checks`.
- On FAIL, read the log in the printed log directory; quote the shortest decisive line.
- Do not claim the checks pass without this output.
