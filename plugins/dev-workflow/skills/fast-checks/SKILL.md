---
name: fast-checks
description: Use whenever running, adding or changing tests, builds or the local/CI check suite, and whenever a test run or build feels slow - keeps the full checks within the time budget from the kit settings (default 180 s, focused runs 30 s), measures durations, and when they grow requires parallel execution and fixing the slow parts instead of accepting the wait.
---

# Keep tests and builds fast

Slow checks get skipped, and agents waiting on them waste whole sessions. The budgets come from the kit settings
(`fullbudget`, `quickbudget`; see `kit-settings`). Defaults: the whole local check in **180 s**, one focused run
(one file or one package) in **30 s**.

## Always

- Time every full check run and report the duration with the result (`check-all.sh` prints `total Ns`).
- During development, run only the focused tests for the change. Run the full suite once per branch, before review
  and before push, not after every edit. Subagents run focused tests only.
- Run independent suites at the same time: test runners in parallel mode, and the lanes of `check-all.sh`
  (see `local-ci`) in parallel.

## When a run is over budget, or 20 % slower than before

Do not accept it, and do not just wait. Fix it in the same piece of work, or, when the fix is large, tell the human
and propose it as its own task right away.

1. **Measure where the time goes.** Never guess.
   - pytest: `pytest --durations=25`; for imports `python -X importtime`.
   - Vitest / Jest: the per-file times in the default reporter; `--reporter=verbose` for per-test times.
   - Builds: the bundler's timing output (for example `vite build --profile`, `tsc --extendedDiagnostics`).
   - `check-all.sh`: the seconds per step in its summary.
2. **Parallelize.**
   - pytest-xdist: `pytest -n auto` (give each worker its own database; separate runs need their own `DATABASE_URL`).
   - Vitest: threads or forks pool with `isolate` only where needed; Jest: `--maxWorkers`.
   - Independent build targets and test packages in parallel lanes; a CI matrix for independent jobs.
3. **Fix the slow parts.**
   - Widen fixture scope (`session` / `module`) for expensive setup that tests do not change; reuse the test database
     (`--reuse-db`) and create schemas once.
   - Remove `sleep` and real timeouts: use fake clocks and explicit waits for conditions.
   - Replace network calls and external services with local fakes; keep one marked integration test for the real one.
   - Avoid rebuilding what did not change: caches for dependencies and builds, incremental type checks.
   - Split huge test files that serialize under xdist; move rare, slow suites (concurrency, end-to-end) behind a marker
     and run them as their own CI step, never deleting them.
4. **Measure again** and write the before and after times in the commit message or report.

## Never

- Delete, skip or weaken tests to get under the budget. Coverage and the spec (see `test-as-spec`) stay complete.
- Raise the budget without the human's yes. When a budget is no longer realistic, propose a new value with the
  measurements; the human changes the setting.
