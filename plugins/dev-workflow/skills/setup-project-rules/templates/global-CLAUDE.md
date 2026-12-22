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

## Japanese writing (all projects)
- Applies to every Japanese text you write: UI strings, emails, manuals, test cases, docs. If the project has its own
  writing guide or glossary (for example `docs/internal/writing-guide.md`), it wins; follow it exactly.
- Write like a polished commercial Japanese web service, not like AI output. Before choosing a term, check how
  established services in the same field word it (their official help centers), and use the majority term. Do not coin
  words, and do not replace standard Sino-Japanese terms with native verbs (確認する not 確かめる, 削除 not 消す,
  変更 not 変える, 入力 not 入れる, 表示 not 出る, 編集 not 直す, 停止 not 止める).
- Style: です・ます調. One idea per sentence. 「〜できます」 not 「〜することができます」. Never use 「〜しましょう」, 「ぜひ」,
  「簡単に」, 「〜となります」, preambles, closing summaries, exclamation marks, emojis or em-dashes. Avoid chains of three
  or more 「の」. Keep developer words (job, 409, backend, query strings) out of user-facing text.
- UI labels: states are nouns (有効, 停止中, 確定), buttons are verbs or 名詞＋する, a dialog's dismiss button is キャンセル,
  customer-facing screens use honorifics.
- Use one term for one concept everywhere, and fix every variant you find (カテゴリ/カテゴリー, 税込/税込み).
- Details: the `ja-help-writing` skill of the manual-kit plugin.
