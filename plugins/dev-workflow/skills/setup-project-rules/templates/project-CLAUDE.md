# <Project name>

<One paragraph: what the product is, the stack, where the backend and frontend live, the development branch.>

## Architecture principles

- <The boundaries that must never break, for example tenant isolation. Every new API gets a test that proves it.>
- **Business rules and transactions live only in the service layer** (each app's `services.py` and its helper
  modules). Views and serializers only validate input and call services.
- **Dependency direction.** <List which app may use which. No reverse imports. Other apps are used only through
  their `services` and `selectors`.>
- **One-off features are plugins.** A feature for only one customer goes into `plugins/<name>/` behind a
  feature flag that is off by default. Standard code never imports a plugin. (Skill: `plugin-for-one-off-features`.)
- **API conventions.** <Prefix, error shape, auth error codes.>
- Never put passwords or secrets in the code.

## Tests are the detailed specification (required)

- Every pytest test function's docstring has exactly two lines: one English, one Japanese.
- The line right above every Vitest `it` / `test` is `// ja: <Japanese>`.
- A test without its sentences fails CI.
- After adding or changing tests, run `python3 scripts/gen_spec.py` to regenerate `docs/90-specification.md`
  and `docs/90-specification.ja.md`, and commit them. Never edit them by hand. CI runs `--check`.
- Test features exhaustively: normal cases, boundaries and errors.

## Code and docstrings (required)

- Every module, class, function and method (private included) outside `migrations/` and `tests/` has an English
  Google-style docstring. `ruff check .` checks the style and `Returns:` / `Raises:`; `python3 scripts/check_docstrings.py`
  checks private names and `Args:`.
- Every public function, class and method has unit tests (`<app>/tests/test_unit_<module>.py`), checked by
  `scripts/check_test_coverage.py`.
- New packages start with docstrings and are added to `scripts/reference_scope.txt`.

## Documentation language rules

- Every document is written in <document language> only. No copy in another language.
  <Delete if none: specs and plans (`docs/superpowers/`) are written in <other language>.>
- `README.md` starts from the `doc-structure` README template and links every chapter under `docs/`.
- User-facing docs are numbered chapters directly under `docs/` (`01`, `02`, `10`, `80`, `90`).
- Screen how-to pages are in `manual/`, not in `docs/`. When a feature is added or changed,
  update its manual page and test cases in the same commit. Retake screenshots after the change is deployed to dev,
  in the next commit.
- Developer docs go in `docs/internal/`, starting with created date, updated date, audience and related
  docs. Diagrams in <Mermaid | draw.io with exported SVG>.

## Specs and plans

- Design specs: `docs/superpowers/specs/`
- Implementation plans: `docs/superpowers/plans/`
- Index: `docs/internal/README.md`; procedures: `docs/internal/development-guide.md`

## Git

- No `Co-Authored-By` or other AI attribution, and no session URLs, in commit messages.
- Branch from `<develop>`. Push the verified sha (`git push origin <sha>:<develop>`), not the moving branch head.
- Never merge into `<production branch>` yourself; a human does that after checking dev.
