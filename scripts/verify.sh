#!/usr/bin/env bash
# Single verification entry point: same command in editor, pre-commit and CI.
# Real checks live in harness_checks.py (stdlib only, cross-platform).
set -euo pipefail
cd "$(dirname "$0")/.."

PY=""
for cand in python3 python; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version 2>&1 | grep -q '^Python 3\.'; then
    PY="$cand"; break
  fi
done
if [[ -z "$PY" ]]; then
  echo "verify: FAIL - no working Python 3 (harness checks require Python 3.10+)" >&2
  exit 1
fi
exec "$PY" scripts/harness_checks.py verify "$@"
