---
name: kit-settings
description: Use when the user asks which claude-dev-kit settings exist or how to change them (reply language, switched-off rules, check time budgets, implementer and reviewer models, push without asking), when a project needs settings different from the user's, and whenever writing any message to the user - every user-facing message is in the configured reply language (default Japanese).
---

# claude-dev-kit settings

A hook gives you the current settings at session start (lines starting with `Reply language:` and
`claude-dev-kit settings:`) and reminds you of the language on every prompt. Follow them; they win over the
defaults written in other skills.

## The settings

| Key | Default | Meaning |
|---|---|---|
| `language` | `Japanese` | The language of every message to the user (see below) |
| `disabled` | empty | Skills of this kit to switch off, comma-separated, for example `test-as-spec, backend-api-rules` |
| `fullbudget` | `180` | Seconds the whole local check may take (see `fast-checks`) |
| `quickbudget` | `30` | Seconds one focused test run may take |
| `implementer` | `sonnet` | Model of implementer subagents (see `agent-team-policy`) |
| `reviewer` | `opus` | Model of reviews, re-reviews and every fix round |
| `autopush` | `true` | After a reviewed and verified implementation, push the verified sha to the development branch without asking. Production is never pushed. `false`: ask before every push |

A switched-off skill is not applied, even when its description matches the task. Its scripts may still be used
when the user asks for them.

## Where to change them

Later layers win:

1. Defaults (the table above).
2. **For the user, in every project:** the dev-workflow plugin options. In Claude Code: `/plugin`, open
   **dev-workflow**, and set the options. From a shell:

   ```bash
   echo '{"language": "English", "fullbudget": "300"}' | claude plugin configure dev-workflow@claude-dev-kit --values-stdin
   ```

3. **For one project:** `.claude/claude-dev-kit.json` in the repository. Commit it to share the project's choices:

   ```json
   {
     "disabled": ["backend-api-rules"],
     "fullbudget": 300,
     "autopush": false
   }
   ```

Changes apply from the next session. To see the merged values:
`python3 <plugin>/scripts/kit_settings.py show` in the project root.

Project-specific document choices (language of docs, Mermaid or draw.io) live in `docs-check.toml` (see `doc-structure`).

## Reply language

All communication with the user is in the `language` setting, even when the conversation so far is in another
language.

- In the reply language: replies, status lines between tool calls, questions, plans shown to the user, summaries,
  recaps, wrap-up text, dialog questions and button labels; reports from subagents and other sessions when relayed
  (translate and condense them); after context compaction; when hooks, skills or tool results are in another language.
- When the user writes one message in another language, keep the configured language unless they ask to switch.
- Not in the reply language: code, identifiers, commands, file paths and exact error messages stay as they are.
  Commit messages, code comments and documents follow the project's language rules. Text for other people
  (PR bodies, issues, emails) follows the project or the recipient.
- If the user asks in chat to switch the language for good, show them how to change the setting; for this
  conversation only, switch at once.
