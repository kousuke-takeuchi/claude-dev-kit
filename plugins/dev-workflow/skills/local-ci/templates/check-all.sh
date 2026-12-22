#!/usr/bin/env bash
# Run the checks of the CI workflow on this machine, in three parallel lanes, and print a summary.
# Use it before pushing when CI cannot run.
#
#   scripts/check-all.sh            every check
#   scripts/check-all.sh --fast     skip the slow checks
#
# Lanes: backend, frontend and misc. Edit the three lane functions to match your CI workflow.
# Logs go to $CHECK_LOG_DIR (default: a new temp directory).
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
FAST=0
[ "${1:-}" = "--fast" ] && FAST=1
LOG_DIR="${CHECK_LOG_DIR:-$(mktemp -d "${TMPDIR:-/tmp}/check-all.XXXXXX")}"
mkdir -p "$LOG_DIR"
PY="${PYTHON:-$ROOT/backend/.venv/bin/python}"
# A database of its own, so this run does not collide with other test runs. Set DATABASE_URL to override.
# export DATABASE_URL="${DATABASE_URL:-postgres://USER:PASSWORD@localhost:5432/myapp_checkall}"

# step NAME COMMAND...: run one check, log it, and record "STATUS SECONDS NAME" in $LOG_DIR/results.
step() {
  local name=$1; shift
  local log="$LOG_DIR/$name.log" start end status
  start=$(date +%s)
  if "$@" >"$log" 2>&1; then status=PASS; else status=FAIL; fi
  end=$(date +%s)
  echo "$status $((end - start)) $name" >>"$LOG_DIR/results"
}

# skip NAME REASON: record a check that could not run.
skip() { echo "SKIP 0 $1 ($2)" >>"$LOG_DIR/results"; }

backend_lane() {
  [ -d "$ROOT/backend" ] || { skip backend "no backend/"; return; }
  cd "$ROOT/backend" || return
  step backend-ruff "$PY" -m ruff check .
  step backend-docstrings "$PY" ../scripts/check_docstrings.py --src . --scope ../scripts/reference_scope.txt
  if [ "$FAST" = 1 ]; then
    step backend-pytest "$PY" -m pytest -q -n auto -p no:cacheprovider
  else
    step backend-pytest "$PY" -m pytest -q -n auto -p no:cacheprovider --cov=. --cov-report=json:"$LOG_DIR/coverage.json"
    step backend-coverage "$PY" ../scripts/check_test_coverage.py --coverage "$LOG_DIR/coverage.json" --src . --scope ../scripts/reference_scope.txt
  fi
}

frontend_lane() {
  local pkg
  for pkg in "$ROOT"/frontend/*/; do
    [ -f "$pkg/package.json" ] || continue
    pkg=$(basename "$pkg")
    step "$pkg-test" sh -c "cd frontend/$pkg && npm test"
    step "$pkg-build" sh -c "cd frontend/$pkg && npm run build"
  done
}

misc_lane() {
  step spec python3 scripts/gen_spec.py --check
  step docs python3 scripts/check_docs.py
  if [ -x manual/.venv/bin/python ]; then
    step manual-build manual/.venv/bin/python tools/manual/build.py
  else
    skip manual-build "manual/.venv not set up"
  fi
  if command -v terraform >/dev/null; then
    step terraform-fmt terraform fmt -check -recursive infra
  else
    skip terraform "terraform not installed"
  fi
}

echo "logs: $LOG_DIR"
start=$(date +%s)
backend_lane & b=$!
frontend_lane & f=$!
misc_lane & m=$!
wait $b $f $m
end=$(date +%s)

echo
sort -k3 "$LOG_DIR/results" | awk '{printf "%-5s %5ss  %s", $1, $2, $3; for (i = 4; i <= NF; i++) printf " %s", $i; print ""}'
echo "total $((end - start))s"
BUDGET="${CHECK_BUDGET:-180}"
if [ $((end - start)) -gt "$BUDGET" ]; then
  echo "WARN: over the ${BUDGET}s budget; find the slow steps and speed them up (parallel runs, slow tests)"
fi
if grep -q '^FAIL' "$LOG_DIR/results"; then
  echo "failed; see the logs in $LOG_DIR"
  exit 1
fi
