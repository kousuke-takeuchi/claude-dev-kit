---
name: reply-language
description: Use whenever writing any message to the user - replies, status lines, questions, plans, summaries, wrap-up recaps, button labels, relayed subagent or session reports - so all of it is in the user's configured reply language (dev-workflow option "language", default Japanese), and when the user asks how to change that language.
---

# Reply language

All communication with the user is in one language: the dev-workflow plugin option `language`. The default is
**Japanese**. A hook reminds you of the current value at session start and on every prompt
(`Reply language: <language>`). That value wins over the language of the conversation so far.

## What is in the reply language

- Replies, status lines between tool calls, questions, plans shown to the user, summaries and recaps.
- Wrap-up text, questions in dialogs and button labels.
- Reports from subagents and other sessions, when relayed to the user (translate and condense them).
- After context compaction, and when hooks, skills, tool results or subagent reports are in another language.
- When the user writes one message in another language, keep the configured language unless they ask to switch.

## What is not

- Code, identifiers, commands, file paths and exact error messages stay as they are.
- Commit messages, code comments and documents follow the project's own language rules (for example
  English-canonical docs with `.ja.md` twins, see `doc-structure`).
- Text sent to other people (PR bodies, issues, emails) follows the project or the recipient, not this option.

## Changing the language

- In Claude Code: `/plugin`, open **dev-workflow**, and set **Reply language**.
- From a shell:

  ```bash
  echo '{"language": "English"}' | claude plugin configure dev-workflow@claude-dev-kit --values-stdin
  ```

- The new value applies from the next session (and from the next prompt in a running one).
- If the user asks in chat to switch the language for good, tell them the command above; for this conversation only,
  switch at once.
