---
name: no-real-data
description: Use when writing sample data, fixtures, seed data, tests, design mockups, plans, specs, docs, subagent briefs or commit messages, and before any push - keep real people's emails, account names and identifiers, and anything read from confidential reference material, out of the repository.
---

# Keep real data out of the repository

## Real identifiers

- Sample data, fixtures, mockups, plans, specs and docs use placeholders: `user@example.com`, `Example Shop`,
  `090-0000-0000`, invented names. Never the user's real email (even when it is in your context), account
  names, real customers, hosts or IP addresses.
- Use the reserved domains for examples: `example.com`, `example.org`, `.test`, `.example`.
- Before every push, grep the outgoing commits for the user's email domain and handle, and for IP addresses:

  ```bash
  git log -p origin/main..HEAD | grep -nE '@gmail|<handle>|\b([0-9]{1,3}\.){3}[0-9]{1,3}\b'
  ```

  A hit in a public repository needs a history rewrite to remove, so check before, not after.

## Confidential reference material

When the work uses confidential material (customer drawings, contracts, internal PDFs), nothing read or measured
from it enters a commit or a commit message: no names, numbers, dates, header wording, measurements, region names,
or descriptions of the content.

- Keep the material and any transcribed values in git-ignored files (for example `docs/references/`).
- Tests, plans and specs use invented values (synthetic names, round numbers). Committed documents describe a
  finding in general terms ("one side has a wider margin"), never with the reference's numbers.
- Keep a git-ignored list of confidential terms and grep for them (history included) before each push.
- Subagent briefs count: a brief copied into a commit carries its values with it.

## Secrets

- Never put passwords, tokens or keys in code, tests, docs or logs. Read them from files outside the repository
  or from environment variables, and never print them.
