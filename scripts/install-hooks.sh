#!/usr/bin/env bash
# Install repo git hooks (pre-commit=policy, commit-msg=format, pre-push=gates)
# by pointing core.hooksPath at hooks/. Safe to re-run.
set -euo pipefail
cd "$(dirname "$0")/.."

git config core.hooksPath hooks
chmod +x hooks/pre-commit hooks/pre-push hooks/commit-msg 2>/dev/null || true
echo "git hooks installed: core.hooksPath=hooks"
echo "  pre-commit  -> policy gate (secrets/paths)"
echo "  commit-msg  -> <type>(<scope>): <subject> format"
echo "  pre-push    -> verify + policy + eval (same as CI)"
