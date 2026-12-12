# Platform adaptation: macOS, Ubuntu, GitLab CI

The scaffold targets three modern environments. Core requirements are
identical everywhere: Python ≥ 3.10 (stdlib only, no installs), bash for
the thin wrappers/hooks, git. Everything else is adaptation detail.

## Common rules

- **Entry points are identical**: `bash scripts/verify.sh` (+ policy/eval/
  cost) in editor, pre-commit, CI — both CI providers run the
  same commands in the same order (`.github/workflows/verify.yml`,
  `.gitlab-ci.yml`).
- **Python discovery is probed, never assumed**: wrappers try `python3`
  then `python` and require a `Python 3.` version banner. This guards the
  WindowsApps `python3` stub (exit 9009), the macOS Xcode CLT stub
  (prompts to install instead of running), and bare Ubuntu images.
- **Line endings are pinned**: `.gitattributes` forces LF for `*.md`,
  `*.py`, `*.sh` and `hooks/*` — a CRLF checkout breaks bash hooks with
  `$'\r'` errors (classic Windows-checkout failure).

## macOS (modern, Apple Silicon / Intel)

- **bash is 3.2 by default** (`/bin/bash` frozen for GPL reasons; default
  shell is zsh). Scaffold scripts are compatible by inspection: no
  associative arrays, `mapfile`, `coproc` or `&>` — they run under 3.2,
  and shebangs use `env bash` explicitly. For parity with CI (bash 5),
  Homebrew `bash` is the recommended upgrade; nothing breaks without it.
- **zsh is the login shell**: invoke gates via `bash scripts/…` exactly as
  documented; do not source them in zsh.
- **APFS is case-insensitive by default** and git defaults
  `core.ignorecase=true`: `AGENTS.md` vs `agents.md` are the same file to
  the filesystem but not to every tool (some tools match `AGENTS.md`
  case-sensitively on Linux, leniently on macOS). Always write canonical
  uppercase names; never create case-variant twins.
- **Python**: CLT `python3` (may be stub until Xcode CLT installed),
  Homebrew, or python.org — the probe loop sorts it out.
- **Git hooks** work via `scripts/install-hooks.sh` (git from CLT/Homebrew;
  `core.hooksPath hooks` is platform-neutral).

## Ubuntu (shell and WSL2)

- **bash 5 + case-sensitive ext4**: the reference environment; CI parity.
- **Python**: 24.04 ships 3.12; older LTS (22.04 = 3.10) still satisfies
  ≥3.10 — below that use deadsnakes/python.org. No pip installs needed
  (stdlib only by design).
- **WSL2 from a Windows host**: expect path-translation noise (Docker bin
  path warnings) and CRLF hazards — `.gitattributes` LF pinning plus
  running gates via `bash scripts/…` inside WSL (not PowerShell) keeps
  behavior identical to native Ubuntu.

## CI mirrors

- `.gitlab-ci.yml` mirrors the primary CI workflow: `test` stage (generator smoke
  tests + harness_checks unit tests), `gates` stage (verify, check-policy,
  eval, cost-report), image `python:3.12-bookworm` (bash + git present).
- Runner requirements: shell/docker executor with bash and python3 on
  PATH — no other tooling (zero-dependency design pays off here).
- Mapping rule: any new gate step added to one CI file must be added to
  the other in the same change; the entry points are identical by
  construction, so drift shows up as a missing step, not different logic.
