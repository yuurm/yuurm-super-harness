#!/usr/bin/env bash
# Hard policy gates (secrets, absolute paths, boundaries) - separate from verify.
set -euo pipefail
cd "$(dirname "$0")/.."

PY=""
for cand in python3 python; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version 2>&1 | grep -q '^Python 3\.'; then
    PY="$cand"; break
  fi
done
if [[ -z "$PY" ]]; then
  echo "check-policy: FAIL - no working Python 3" >&2
  exit 1
fi
exec "$PY" scripts/harness_checks.py policy "$@"
