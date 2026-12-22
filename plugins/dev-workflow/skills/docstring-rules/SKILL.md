---
name: docstring-rules
description: Use when writing or reviewing Python modules, classes, functions or methods in a project that requires Google-style English docstrings everywhere (private names included) and a unit test for every public symbol, or when setting up the checkers for that (ruff D/DOC rules, check_docstrings.py, check_test_coverage.py).
---

# Google docstrings and unit tests for every public symbol

## The rules

- Every module, class, function and method outside `migrations/` and `tests/` has an English
  Google-style docstring. Private names (`_name`) count. Dunders are exempt except `__init__` and `__call__`.
- A function with parameters (other than `self`, `cls`, `*args`, `**kwargs` and configured
  names such as Django's `request`) has an `Args:` section.
- A function that returns a value has `Returns:`. A function that raises on purpose has `Raises:`.
- Every public function, class and method has a unit test in `<package>/tests/test_unit_<module>.py`:
  its body runs in the suite, and its name appears in the package's tests.
- New packages start with docstrings and go into the scope file at once.

```python
def place_order(table_id: int, lines: list[Line]) -> Order:
    """Place an order for a table.

    Args:
        table_id: The table that orders.
        lines: The ordered items; at least one.

    Returns:
        The saved order.

    Raises:
        TableClosed: If the table is not open.
    """
```

## The checkers

| Tool | Checks |
|---|---|
| `ruff` with `D` (convention `google`), `DOC201`, `DOC501` | style, `Returns:` and `Raises:` sections |
| `scripts/check_docstrings.py` (this skill) | missing docstrings incl. private names, missing `Args:` |
| `scripts/check_test_coverage.py` (this skill) | public symbols never executed by tests or never named in them |

ruff settings (`pyproject.toml`):

```toml
[tool.ruff.lint]
select = ["E", "F", "I", "D", "DOC201", "DOC501"]
preview = true          # DOC rules are in preview
[tool.ruff.lint.pydocstyle]
convention = "google"
[tool.ruff.lint.per-file-ignores]
"**/tests/**" = ["D", "DOC"]
"**/migrations/**" = ["D", "DOC"]
"conftest.py" = ["D"]
```

Keep `per-file-ignores` to tests, migrations and conftest only. `check_test_coverage.py --pyproject`
reports a finished package that is still ignored there.

## Setting it up

1. Copy both scripts from `scripts/` into the project's `scripts/` (they import each other, keep them together).
2. Write `reference_scope.txt`: one finished package per line (`myapp.orders` or `myapp/orders`), relative to `--src`.
3. Run:

   ```bash
   python3 scripts/check_docstrings.py --src backend --scope scripts/reference_scope.txt --exempt request
   pytest --cov=. --cov-report=json:coverage.json
   python3 scripts/check_test_coverage.py --coverage coverage.json --src backend --scope scripts/reference_scope.txt --pyproject backend/pyproject.toml
   ```

4. Put the three commands in CI. Symbols tests cannot reach in a meaningful way go into an
   `--allowed` file, one `dotted.name  # reason` per line. Keep that list short.
5. Optional: build an API reference with Sphinx autodoc from the same scope list. Do not commit the HTML.
