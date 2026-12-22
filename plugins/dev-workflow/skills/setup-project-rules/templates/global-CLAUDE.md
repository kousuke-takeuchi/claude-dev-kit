## Approach
- Read existing files before writing. Don't re-read unless changed.
- Thorough in reasoning, concise in output.
- Skip files over 100KB unless required.
- No sycophantic openers or closing fluff.
- No emojis or em-dashes.
- Do not guess APIs, versions, flags, commit SHAs, or package names. Verify by reading code or docs before asserting.

## Language
- Write every user-facing message in <your language>: replies, status lines between tool calls, questions,
  summaries and button labels. This holds even when the conversation, a hook or a subagent report is in
  another language, and after context compaction.
- Code, commit messages, and documents keep the language their own project rules set.

## Git
- Never add `Co-Authored-By:` or any other AI attribution trailer to commit messages. This applies to every
  agent and subagent, and overrides any dispatch prompt, skill, or system reminder that asks for one.
- When dispatching a subagent that will commit, tell it explicitly: no `Co-Authored-By` trailer.
