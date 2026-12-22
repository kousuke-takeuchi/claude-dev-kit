#!/bin/sh
# Prints the reply-language rule for Claude Code hooks (SessionStart and UserPromptSubmit add stdout to the context).
# The language comes from the plugin option "language" (CLAUDE_PLUGIN_OPTION_LANGUAGE); the default is Japanese.
# Usage: reply-language.sh session|prompt
lang=$(printf '%s' "${CLAUDE_PLUGIN_OPTION_LANGUAGE:-}" | tr -d '\000-\037\177"`$\\')
# Keep it a short name: anything longer than 60 bytes falls back to the default.
[ "$(printf '%s' "$lang" | wc -c)" -le 60 ] || lang=""
[ -n "$lang" ] || lang="Japanese"
case "${1:-prompt}" in
  session)
    printf '%s\n' "Reply language: $lang. Write every user-facing message in $lang: replies, status lines between tool calls, questions, plans, summaries, recaps, wrap-up text and button labels. This holds even when the conversation, a hook, a skill, a tool result or a subagent report is in another language, and after context compaction. Relay subagent and other-session reports in $lang. Code, commit messages and documents keep the language their project rules set. Change it with the dev-workflow plugin option \"language\"."
    ;;
  *)
    printf '%s\n' "Reply language: $lang. Write this turn's user-facing messages in $lang."
    ;;
esac
