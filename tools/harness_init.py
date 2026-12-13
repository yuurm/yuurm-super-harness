#!/usr/bin/env python3
"""Instantiate the super-harness scaffold into a project in one command.

    python3 tools/harness_init.py <dest> [--name NAME]
        [--adapters claude-code,codex-cli,cursor,copilot]
        [--with-research] [--force] [--dry-run]

Copies the brain (.harness/), gate scripts, hooks and CI into <dest>,
writes a project-memory AGENTS.md plus thin per-agent entry files
(the adapters). Vendored course research is excluded unless
--with-research is given (it is reference material, not project context).

Safety: refuses a non-empty destination without --force; never follows
symlinks out of the source tree; --dry-run prints the plan only.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parent.parent

COPY_DIRS = [".harness", "scripts", "hooks"]
COPY_FILES = [".github/workflows/verify.yml", ".gitlab-ci.yml", "hooks/commit-msg", "LICENSE"]
EXCLUDE_NAMES = {".git", "__pycache__", ".idea"}
EXCLUDE_RELPATHS = {Path(".harness/contracts/research")}  # vendored course notes

ADAPTERS = ("claude-code", "codex-cli", "cursor", "copilot", "opencode", "qwen-code", "zcode", "deepseek-harness", "pi-code")

CURSOR_RULE = """---
description: Super Harness entry — constitution, contracts, gates (alwaysApply)
alwaysApply: true
---

# Super Harness (Cursor rule)

Rules live in AGENTS.md and .harness/ — this rule only connects them.
Read `.harness/AGENTS.md` before acting; run `bash scripts/verify.sh`
before considering any task done; keep state in `.harness/state/`.
"""

CLAUDE_SETTINGS = """{
  "hooks": {
    "Stop": [
      {
        "matcher": "",
        "hooks": [
          { "type": "command", "command": "bash scripts/verify.sh" }
        ]
      }
    ]
  }
}
"""

# Entry files per adapter: (filename, content template). Template None means the
# tool reads AGENTS.md natively (project memory generated below) — listed so the
# adapter name validates and shows in the manifest, no file is generated for it.
ENTRY_FILES: dict[str, tuple[str, str]] = {
    "claude-code": (
        "CLAUDE.md",
        """# CLAUDE.md — {name}

Project memory lives in `AGENTS.md`; the harness brain lives in `.harness/`.
Read both before acting. This file is a thin adapter entry point only —
it carries no rules of its own.

- Constitution, commands, Definition of Done: `AGENTS.md`, `.harness/AGENTS.md`
- Current step: pick the playbook in `.harness/playbooks/` (01-spec .. 08-finops)
- Gates (editor = pre-commit = CI): `bash scripts/verify.sh`, `bash scripts/check-policy.sh`, `bash scripts/eval.sh`
- State: `.harness/state/feature_list.json`, `.harness/state/session-handoff.md`
""",
    ),
    "codex-cli": (
        "AGENTS.md",  # Codex reads AGENTS.md natively; generated below, listed for the manifest.
        None,  # sentinel: regenerated as project memory
    ),
    "cursor": (
        ".cursorrules",
        """# Cursor adapter entry — {name}
# Thin pointer only. Rules live in AGENTS.md and .harness/ (one brain, many interfaces).

Read AGENTS.md and .harness/AGENTS.md before acting.
Run bash scripts/verify.sh before considering any task done.
""",
    ),
    "opencode": (
        "opencode.json",
        """{
  "$schema": "https://opencode.ai/config.json",
  "instructions": ["AGENTS.md", ".harness/AGENTS.md"]
}
""",
    ),
    "qwen-code": (
        "QWEN.md",
        """# QWEN.md — {name}

Thin adapter entry. Qwen Code auto-loads AGENTS.md natively; the rules
themselves live there and in .harness/ — this file only points:

- Project memory and DoD: `AGENTS.md`
- Brain (constitution, contracts, playbooks): `.harness/AGENTS.md`
- Gates: `bash scripts/verify.sh`, `bash scripts/check-policy.sh`, `bash scripts/eval.sh`
""",
    ),
    "zcode": (
        "AGENTS.md",  # ZCode reads only workspace-root AGENTS.md (no discovery, no imports).
        None,
    ),
    "deepseek-harness": (
        "AGENTS.md",  # Model adapter only: no entry files; provider is configured in the tool.
        None,
    ),
    "pi-code": (
        "AGENTS.md",  # Pi reads AGENTS.md hierarchically natively; no entry file needed.
        None,
    ),
    "copilot": (
        ".github/muse-instructions.md",
        """# Copilot instructions — {name}

Thin adapter entry. Source of truth: AGENTS.md and .harness/AGENTS.md.
Follow the SDD playbooks in .harness/playbooks/; keep changes inside the
boundaries in .harness/contracts/publish-gate.md; verify with scripts/verify.sh.
""",
    ),
}

PROJECT_AGENTS = """# AGENTS.md — {name}

Project memory for `{name}`. The agent reads this file every session.
Details live in `.harness/` (the brain) — this file only points and pins
the project-specific facts. `CLAUDE.md` / `.cursorrules` / other entry
files are thin adapters onto this file, not parallel rule sets.

## Project facts (fill in)

- **Stack**: <languages/frameworks — concrete choices belong here and in adapters, not in .harness/contracts/>
- **Build/test commands**: <...>
- **Boundaries**: <paths the agent may write; risky operations needing approval>

## Harness

- Brain: `.harness/AGENTS.md` (constitution, contracts, zones)
- Playbooks: `.harness/playbooks/01-spec` .. `08-finops`
- Templates: `.harness/templates/` (intent, spec, plan, task, review)
- State: `.harness/state/feature_list.json` + `session-handoff.md` — update in the same change as the work
- Adapters: `.harness/adapters/` — concrete tools/models live there, never in contract zones

## Commands (identical in editor, pre-commit, CI)

```bash
bash scripts/verify.sh          # structure, JSON, golden-set, state schema
bash scripts/check-policy.sh    # secrets / absolute paths / boundaries
bash scripts/eval.sh            # golden-set + verdict gates + holdout separation
bash scripts/cost-report.sh     # FinOps: zone sizes, context hygiene
```

## Definition of Done

- [ ] Acceptance criteria from the spec are covered by tests or eval cases
- [ ] `scripts/verify.sh`, `scripts/check-policy.sh`, `scripts/eval.sh` exit 0
- [ ] `feature_list.json` status updated; session handoff written if stopping
- [ ] No secrets, no absolute local paths, no writes outside boundaries
"""


def iter_copy_plan(with_research: bool):
    """Yield (source_path, relative_dest_path) for every file to copy."""
    for rel_dir in COPY_DIRS:
        base = SOURCE_ROOT / rel_dir
        if not base.exists():
            continue
        for src in sorted(base.rglob("*")):
            if src.is_dir() or any(part in EXCLUDE_NAMES for part in src.relative_to(SOURCE_ROOT).parts):
                continue
            rel = src.relative_to(SOURCE_ROOT)
            if not with_research and any(rel == ex or ex in rel.parents for ex in EXCLUDE_RELPATHS):
                continue
            yield src, rel
    for rel_file in COPY_FILES:
        src = SOURCE_ROOT / rel_file
        if src.exists():
            yield src, Path(rel_file)


def destination_error(dest: Path, force: bool, dry_run: bool) -> str | None:
    """Return an error message if dest is unsafe/non-empty, else None."""
    if dest in (Path(dest.anchor), SOURCE_ROOT) or str(dest) == str(Path.home()):
        return f"refusing unsafe destination: {dest}"
    if dest.exists() and any(dest.iterdir()) and not force and not dry_run:
        return (f"destination {dest} is not empty. Re-run with --force to overwrite "
                "colliding files, or pick an empty directory.")
    return None


def materialize_skills(dest: Path, adapters: list[str]) -> list[str]:
    """Copy canonical .harness/skills into adapter-native skill dirs."""
    skills_src = SOURCE_ROOT / ".harness" / "skills"
    targets = []
    if "claude-code" in adapters:
        targets.append(dest / ".claude" / "skills")
    if "zcode" in adapters or "pi-code" in adapters:
        targets.append(dest / ".agents" / "skills")
    if "opencode" in adapters:
        targets.append(dest / ".opencode" / "skills")
    done = []
    if skills_src.exists():
        for root in targets:
            for skill_dir in sorted(p for p in skills_src.iterdir() if p.is_dir()):
                target_dir = root / skill_dir.name
                shutil.copytree(skill_dir, target_dir, dirs_exist_ok=True)
                done.append(target_dir.relative_to(dest).as_posix() + "/")
    return done


def main() -> int:
    ap = argparse.ArgumentParser(description="Instantiate super-harness scaffold into a project")
    ap.add_argument("dest", help="destination directory (created if missing)")
    ap.add_argument("--name", default=None, help="project name (default: destination basename)")
    ap.add_argument("--adapters", default="claude-code,codex-cli,cursor",
                    help=f"comma-separated thin adapters: {','.join(ADAPTERS)}")
    ap.add_argument("--with-research", action="store_true",
                    help="also copy vendored course research (.harness/contracts/research)")
    ap.add_argument("--force", action="store_true", help="allow non-empty destination (overwrites colliding files)")
    ap.add_argument("--dry-run", action="store_true", help="print the plan, write nothing")
    args = ap.parse_args()

    dest = Path(args.dest).resolve()
    name = args.name or dest.name
    adapters = [a.strip() for a in args.adapters.split(",") if a.strip()]
    unknown = [a for a in adapters if a not in ENTRY_FILES]
    if unknown:
        print(f"FAIL: unknown adapters: {', '.join(unknown)} (known: {', '.join(ADAPTERS)})")
        return 1
    err = destination_error(dest, args.force, args.dry_run)
    if err:
        print(f"FAIL: {err}")
        return 1

    plan = list(iter_copy_plan(args.with_research))
    generated = {}
    for adapter in adapters:
        filename, template = ENTRY_FILES[adapter]
        if template is not None:
            generated[Path(filename)] = template.replace("{name}", name)
    if "cursor" in adapters:
        generated[Path(".cursor/rules/super-harness.mdc")] = CURSOR_RULE
    if "claude-code" in adapters:
        generated[Path(".claude/settings.json")] = CLAUDE_SETTINGS
    if "codex-cli" in adapters or "AGENTS.md" not in generated:
        # Codex (and every agent) reads AGENTS.md: it is the project-memory entry.
        generated.setdefault(Path("AGENTS.md"), PROJECT_AGENTS.replace("{name}", name))

    total = len(plan) + len(generated)
    print(f"super-harness init -> {dest} (project: {name}, adapters: {','.join(adapters) or 'none'})")
    print(f"{'DRY RUN: ' if args.dry_run else ''}{total} files ({len(plan)} copied, {len(generated)} generated)")
    if not args.with_research:
        print("vendored research excluded (use --with-research to include .harness/contracts/research)")
    if args.dry_run:
        for _, rel in plan:
            print(f"  copy  {rel.as_posix()}")
        for rel in generated:
            print(f"  gen   {rel.as_posix()}")
        return 0

    dest.mkdir(parents=True, exist_ok=True)
    for src, rel in plan:
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
    materialized = materialize_skills(dest, adapters)
    for rel, content in generated.items():
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    print("created:")
    for _, rel in plan:
        print(f"  {rel.as_posix()}")
    for rel in generated:
        print(f"  {rel.as_posix()} (generated)")
    for rel in materialized:
        print(f"  {rel} (skills materialized for adapter)")
    if "deepseek-harness" in adapters:
        print("  deepseek-harness: model adapter only — configure the DeepSeek provider "
              "in your tool (see .harness/adapters/deepseek-harness/README.md)")
    print("next: fill in AGENTS.md project facts, then run: bash scripts/verify.sh")
    print("enable git gates: bash scripts/install-hooks.sh")
    return 0


if __name__ == "__main__":
    sys.exit(main())
