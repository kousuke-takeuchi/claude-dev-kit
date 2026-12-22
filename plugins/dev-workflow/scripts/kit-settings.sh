#!/bin/sh
# Hook entry point: runs kit_settings.py with python3, or prints the language rule alone without python3.
dir=$(dirname "$0")
if command -v python3 >/dev/null 2>&1; then
  exec python3 "$dir/kit_settings.py" "$@"
fi
lang=$(printf '%s' "${CLAUDE_PLUGIN_OPTION_LANGUAGE:-}" | tr -d '\000-\037\177"`$\\')
{ [ -n "$lang" ] && [ "$(printf '%s' "$lang" | wc -c)" -le 60 ]; } || lang="Japanese"
printf '%s\n' "Reply language: $lang. Write every user-facing message in $lang."
