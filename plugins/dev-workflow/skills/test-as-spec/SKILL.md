---
name: test-as-spec
description: Use when writing, changing or reviewing tests (pytest, Vitest, Jest) in a project that treats tests as its detailed specification, or when setting that up - every test carries one English and one Japanese sentence, and gen_spec.py turns them into bilingual spec documents that CI checks for freshness.
---

# Tests are the detailed specification

Each automated test states one rule of the product in two languages. A script collects
the sentences into `docs/90-specification.md` (English, canonical) and
`docs/90-specification.ja.md` (Japanese). Nobody edits those files by hand.

## The rules

- **pytest:** the docstring of every `test_*` function (also methods of `Test*` classes)
  has exactly two non-empty lines. Line 1 is English, line 2 is Japanese.

  ```python
  def test_cancel_after_payment_is_refused():
      """Cancelling an order that is already paid returns 409 order_paid.
      支払い済みの注文を取り消すと 409 order_paid になる。"""
  ```

- **Vitest / Jest:** the line right above every `it(...)` / `test(...)` / `it.each(...)(...)`
  is `// ja: <Japanese sentence>`. The test name itself is the English sentence.

  ```ts
  // ja: 合計が 0 円のときは支払いボタンを押せない
  it("disables the pay button when the total is zero", () => { ... });
  ```

- Write the sentence as a rule of the product, not as a description of the test code.
  Good: "A guest cannot order from a closed table." Bad: "test_order_closed works."
- One test, one rule. Split a test when the sentence needs "and".
- A test without a valid pair fails `gen_spec.py` and therefore CI.
- After adding or changing tests, regenerate and commit the two spec files in the same commit.
- Cover each feature exhaustively: normal cases, boundaries and errors.

## Setting it up in a project

1. Copy `scripts/gen_spec.py` from this skill into the project (for example `scripts/gen_spec.py`).
2. Optionally add `spec.toml` in the project root (see `spec.example.toml` in this skill)
   to set the test globs, the output paths, section titles and the navigation line.
   Without it, the defaults are `**/tests/test_*.py`, `**/*.test.ts(x)` and `docs/90-specification(.ja).md`.
3. Run `python3 scripts/gen_spec.py` once and commit the generated files.
4. Add `python3 scripts/gen_spec.py --check` to CI. It fails when a clause is missing
   or the generated files are stale.
5. Add the rules above to the project's `CLAUDE.md` (the `setup-project-rules` skill has a template).

Python 3.11 or later is needed (`tomllib`).

## Checklist before committing tests

- [ ] Every new or changed test has the English / Japanese pair.
- [ ] `python3 scripts/gen_spec.py` ran and the spec files are in the commit.
- [ ] `python3 scripts/gen_spec.py --check` exits 0.
