---
name: manual-screenshots
description: Use when a user manual, help page or manual test case needs screenshots of a web app, or when screenshots must be retaken after a UI change - manual_shots.py drives Playwright from a shots.yaml list, logs in per role, runs preparation steps, and draws numbered rectangle callouts that match the page's numbered steps.
---

# Screenshots with numbered callouts

`scripts/manual_shots.py` reads `manual/shots.yaml`, opens each page as a role, runs its steps,
draws a rectangle and a numbered badge around each mark, and writes `manual/_images/<id>.png`.
The callouts are drawn from the live element positions, so they stay correct when the layout changes.

![example](example/_images/example-form.png)

## Set up in a project

1. Copy `scripts/manual_shots.py` and `scripts/marks.js` into the project (same folder), for example `scripts/manual_shots/`.
2. Install: `pip install pyyaml playwright` and `playwright install chromium` (the full build, not `--only-shell`:
   only the full build renders date and time inputs in the page locale).
3. Write `manual/shots.yaml` from `example/shots.yaml`. The format is in the script's docstring.
4. If shots log in, write an accounts file **outside the repository** (mode 600):
   `{"owner": {"username": "...", "password": "..."}}`. Point `settings.accounts_file` or the
   `MANUAL_SHOTS_ACCOUNTS` environment variable at it. Never commit it, never print it.
5. Run: `python3 scripts/manual_shots/manual_shots.py --shots manual/shots.yaml --base https://dev.example.com`.

## Writing a shot

- One shot per screen state that a manual page shows. The id is the image name.
- `marks[].n` equals the number of the step on the manual page that the element belongs to.
  Numbers may skip when a second image of the same page carries later steps.
- Prefer accessible locators: `{role, name}` (exact), `{label}`, `{placeholder}`; then `{test_id}`; `{text}` last.
- Use `badge: top|left|bottom|right` when the default badge place covers something important.
- Use steps (`click`, `fill`, `select`, `wait`, `goto`) to reach the state; end with a `wait` on something
  that proves the state is reached.
- Use a fixed `--clock` for reproducible times on screen.

## When to retake

- Shots are taken from a deployed environment (for example dev). When a feature changes, update the manual page
  and test cases in the same commit, deploy, then retake the screenshots and commit them in the next commit.
  Until then the old images stay.
- When a step and a mark disagree, fix the step to match the real work, fix the mark in `shots.yaml`, and retake.
- A missing mark fails that shot and the run continues; the summary lists every failure.

## Testing

`tests/test_manual_shots.py` covers the pure functions (format validation, badge placement). Copy it next to the
script and keep it passing when you change the format. The browser part is checked by running the example:

```bash
cd example && python3 -m http.server 8765 &
python3 ../scripts/manual_shots.py --shots shots.yaml --base http://localhost:8765
```
