#!/usr/bin/env python3
"""Super Harness check core: verify / policy / eval / cost.

Stdlib only. One implementation, called by verify.sh / verify.ps1 /
check-policy.sh / eval.sh / cost-report.sh in editors, pre-commit and CI,
so every sensor uses the same criteria.

Usage:
    python3 scripts/harness_checks.py verify [--root DIR]
    python3 scripts/harness_checks.py policy [--root DIR]
    python3 scripts/harness_checks.py eval   [--root DIR]
    python3 scripts/harness_checks.py cost   [--root DIR] [--strict]

Exit code 0 = pass, 1 = violations found (each printed as FAIL: ...).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# --------------------------------------------------------------------------
# Scaffold contract: paths every instantiated project must contain.
# --------------------------------------------------------------------------
REQUIRED_PATHS = [
    "LICENSE",
    "AGENTS.md",
    ".harness/AGENTS.md",
    ".harness/playbooks/01-spec/README.md",
    ".harness/playbooks/02-plan/README.md",
    ".harness/playbooks/03-implement/README.md",
    ".harness/playbooks/04-verify/README.md",
    ".harness/playbooks/05-build/README.md",
    ".harness/playbooks/06-review/README.md",
    ".harness/playbooks/07-deploy/README.md",
    ".harness/playbooks/08-finops/README.md",
    ".harness/contracts/task-contract.md",
    ".harness/contracts/handoff-contract.md",
    ".harness/contracts/output-contract.md",
    ".harness/contracts/routing.yaml",
    ".harness/contracts/tech-radar.md",
    ".harness/contracts/platforms.md",
    ".harness/contracts/tool-registry.md",
    ".harness/contracts/decisions-open.md",
    ".harness/contracts/meta-harness.md",
    ".harness/contracts/domain-wiki.md",
    ".harness/contracts/domain-facts.json",
    ".harness/contracts/navigation.md",
    ".harness/contracts/navigation.json",
    ".harness/contracts/licenses.md",
    ".gitlab-ci.yml",
    ".harness/contracts/secrets-model.md",
    ".harness/contracts/publish-gate.md",
    ".harness/contracts/audit-model.md",
    ".harness/contracts/caller-context.md",
    ".harness/contracts/memory-layers.md",
    ".harness/contracts/retrieval-pipeline.md",
    ".harness/contracts/execution/README.md",
    ".harness/evals/golden-set/README.md",
    ".harness/evals/regression-gate/README.md",
    ".harness/evals/verdict-gates/README.md",
    ".harness/skills/README.md",
    ".harness/skills/registry.yaml",
    ".harness/state/README.md",
    ".harness/state/feature_list.json",
    ".harness/state/tech-debt.json",
    ".harness/state/session-handoff.md",
    ".harness/state/handoffs/README.md",
    ".harness/templates/handoff-packet.md",
    ".harness/templates/intent.md",
    ".harness/templates/spec.md",
    ".harness/templates/plan.md",
    ".harness/templates/task.md",
    ".harness/templates/review.md",
    ".harness/templates/run-brief.md",
    ".harness/templates/run-card.md",
    ".harness/templates/research-note.md",
    "scripts/harness_checks.py",
    "scripts/verify.sh",
    "scripts/check-policy.sh",
    "scripts/eval.sh",
    "scripts/cost-report.sh",
    "scripts/install-hooks.sh",
    "hooks/commit-msg",
    "hooks/pre-commit",
    "hooks/pre-push",
    ".github/workflows/verify.yml",
]

JSON_FILES = [
    ".harness/state/feature_list.json",
    ".harness/contracts/domain-facts.json",
    ".harness/contracts/navigation.json",
    ".harness/state/tech-debt.json",
]

FEATURE_STATUSES = {"new", "spec", "plan", "implement", "verify", "done", "blocked", "failed"}

FACT_STATUSES = {"DOC", "POC", "UNVERIFIED", "ARCH"}

NAVIGATION_KINDS = {"navigator", "index", "map", "codegraph"}

TECH_DEBT_STATUSES = {"open", "in-progress", "done", "waived"}
TECH_DEBT_PRIORITIES = {"now", "next", "later"}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# Golden set (shared by verify and eval)
# --------------------------------------------------------------------------
def golden_cases(root: Path):
    """Yield (file, lineno, case_dict). Raises ValueError with location on bad JSON."""
    golden_dir = root / ".harness" / "evals" / "golden-set"
    for path in sorted(golden_dir.glob("*.jsonl")):
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                case = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path.name}:{lineno}: invalid JSON: {exc}") from exc
            yield path, lineno, case


def validate_golden(root: Path, failures: list[str]) -> int:
    """Validate both golden-set schemas. Returns number of cases."""
    seen_ids: dict[str, str] = {}
    count = 0
    # basename index of .harness docs for `source` resolution (schema A)
    harness_basenames = {
        p.name for p in (root / ".harness").rglob("*") if p.is_file()
    }
    try:
        cases = list(golden_cases(root))
    except ValueError as exc:
        failures.append(f"golden-set: {exc}")
        return 0
    if not cases:
        failures.append("golden-set: no cases found (*.jsonl empty or missing)")
    for path, lineno, case in cases:
        count += 1
        loc = f"{path.name}:{lineno}"
        cid = case.get("id")
        if not cid:
            failures.append(f"{loc}: missing 'id'")
            continue
        if cid in seen_ids:
            failures.append(f"{loc}: duplicate case id {cid!r} (first in {seen_ids[cid]})")
        seen_ids[cid] = loc
        if "prompt" in case:  # schema A: citation / refusal / metadata
            for field in ("type", "prompt", "expected", "source"):
                if field not in case:
                    failures.append(f"{loc} ({cid}): schema A missing '{field}'")
            src = case.get("source", "")
            if src and Path(src).name not in harness_basenames:
                failures.append(f"{loc} ({cid}): source {src!r} not found under .harness/")
        elif "kind" in case:  # schema B: allocation-review / policy-boundary
            for field in ("kind", "input", "expected"):
                if field not in case:
                    failures.append(f"{loc} ({cid}): schema B missing '{field}'")
            inp = case.get("input") or {}
            for field in ("intent", "spec", "context"):
                if field not in inp:
                    failures.append(f"{loc} ({cid}): schema B input missing '{field}'")
            exp = case.get("expected") or {}
            if exp.get("verdict") not in ("pass", "fail"):
                failures.append(f"{loc} ({cid}): schema B expected.verdict must be pass|fail")
            if not isinstance(exp.get("checklist"), list) or not exp["checklist"]:
                failures.append(f"{loc} ({cid}): schema B expected.checklist must be a non-empty list")
        else:
            failures.append(f"{loc} ({cid}): unknown case schema (need prompt/schema A or kind/schema B)")
    return count


def skill_coverage_failures(root: Path) -> list[str]:
    """Every skill dir carrying SKILL.md must have >=1 eval case.

    Directories without SKILL.md are external pointers (registry entries
    whose bodies live upstream) and are exempt by construction.
    """
    failures = []
    skills_dir = root / ".harness" / "skills"
    if not skills_dir.exists():
        return failures
    for skill_dir in sorted(skills_dir.iterdir()):
        if not skill_dir.is_dir() or not (skill_dir / "SKILL.md").exists():
            continue
        evals_dir = skill_dir / "evals"
        cases = [p for p in evals_dir.glob("*") if p.is_dir()] if evals_dir.exists() else []
        if not cases:
            failures.append(
                f".harness/skills/{skill_dir.name}: SKILL.md present but no eval cases "
                "(evals/<case>/prompt.md + graders/criteria.md required)")
    return failures


def validate_domain_facts(data, failures: list[str]) -> int:
    """Schema for .harness/contracts/domain-facts.json (contracts/domain-wiki.md).

    [DOC]/[POC] claims must be auditable: source + verified_at required.
    [UNVERIFIED] claims must carry a decay_trigger naming what settles them.
    """
    facts = (data or {}).get("facts")
    if not isinstance(facts, list):
        failures.append("domain-facts.json: 'facts' must be a list")
        return 0
    seen: set[str] = set()
    for i, f in enumerate(facts):
        loc = f"domain-facts.json: facts[{i}]"
        if not isinstance(f, dict):
            failures.append(f"{loc}: must be an object")
            continue
        for field in ("id", "claim", "scope", "status"):
            if field not in f:
                failures.append(f"{loc}: missing '{field}'")
        fid = f.get("id", "")
        if fid in seen:
            failures.append(f"{loc}: duplicate fact id {fid!r}")
        seen.add(fid)
        status = f.get("status")
        if status not in FACT_STATUSES:
            failures.append(f"{loc} ({fid}): status {status!r} not in {sorted(FACT_STATUSES)}")
        if status in ("DOC", "POC"):
            if not f.get("source"):
                failures.append(f"{loc} ({fid}): [{status}] requires a non-empty 'source'")
            if not f.get("verified_at"):
                failures.append(f"{loc} ({fid}): [{status}] requires 'verified_at'")
        if status == "UNVERIFIED" and not f.get("decay_trigger"):
            failures.append(f"{loc} ({fid}): [UNVERIFIED] requires a 'decay_trigger'")
    return len(facts)


def validate_tech_debt(data, failures: list[str]) -> int:
    """Schema for .harness/state/tech-debt.json: every open item must name
    its research question and the trigger that will revisit it — a backlog
    entry without a trigger is a place where debt goes to be forgotten.
    """
    items = (data or {}).get("items")
    if not isinstance(items, list):
        failures.append("tech-debt.json: 'items' must be a list")
        return 0
    seen: set[str] = set()
    for i, it in enumerate(items):
        loc = f"tech-debt.json: items[{i}]"
        if not isinstance(it, dict):
            failures.append(f"{loc}: must be an object")
            continue
        for field in ("id", "title", "area", "status", "priority", "research_question", "trigger"):
            if field not in it:
                failures.append(f"{loc}: missing '{field}'")
        tid = it.get("id", "")
        if tid in seen:
            failures.append(f"{loc}: duplicate item id {tid!r}")
        seen.add(tid)
        if it.get("status") not in TECH_DEBT_STATUSES:
            failures.append(f"{loc} ({tid}): status {it.get('status')!r} not in {sorted(TECH_DEBT_STATUSES)}")
        if it.get("priority") not in TECH_DEBT_PRIORITIES:
            failures.append(f"{loc} ({tid}): priority {it.get('priority')!r} not in {sorted(TECH_DEBT_PRIORITIES)}")
    return len(items)


def validate_navigation(data, root: Path, failures: list[str]) -> int:
    """Schema for .harness/contracts/navigation.json (contracts/navigation.md).

    Ids unique, kinds valid, and every entry path must exist under root:
    a dead pointer in the navigator layer is rot the gate catches before
    an agent trusts it mid-task.
    """
    entries = (data or {}).get("entries")
    if not isinstance(entries, list):
        failures.append("navigation.json: 'entries' must be a list")
        return 0
    seen: set[str] = set()
    for i, e in enumerate(entries):
        loc = f"navigation.json: entries[{i}]"
        if not isinstance(e, dict):
            failures.append(f"{loc}: must be an object")
            continue
        for field in ("id", "path", "kind"):
            if field not in e:
                failures.append(f"{loc}: missing '{field}'")
        eid = e.get("id", "")
        if eid in seen:
            failures.append(f"{loc}: duplicate entry id {eid!r}")
        seen.add(eid)
        if e.get("kind") not in NAVIGATION_KINDS:
            failures.append(f"{loc} ({eid}): kind {e.get('kind')!r} not in {sorted(NAVIGATION_KINDS)}")
        p = e.get("path", "")
        if p and not (root / p).exists():
            failures.append(f"{loc} ({eid}): path {p!r} does not exist (dead pointer)")
    return len(entries)


# --------------------------------------------------------------------------
# verify
# --------------------------------------------------------------------------
def check_verify(root: Path) -> int:
    failures: list[str] = []
    print("==> verify: structure")
    missing = [p for p in REQUIRED_PATHS if not (root / p).exists()]
    for p in missing:
        failures.append(f"missing required path: {p}")
    print(f"structure: {len(REQUIRED_PATHS) - len(missing)}/{len(REQUIRED_PATHS)} required paths present")

    print("==> verify: json validity")
    parsed = {}
    for rel in JSON_FILES:
        p = root / rel
        if not p.exists():
            continue
        try:
            parsed[rel] = load_json(p)
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            failures.append(f"{rel}: invalid JSON: {exc}")
    print(f"json: {len(parsed)}/{len(JSON_FILES)} files parse")

    print("==> verify: golden-set schema")
    n = validate_golden(root, failures)
    print(f"golden-set: {n} cases schema-valid (errors listed below, if any)")

    print("==> verify: state feature_list schema")
    fl = parsed.get(".harness/state/feature_list.json") or {}
    features = fl.get("features")
    if not isinstance(features, list):
        failures.append("feature_list.json: 'features' must be a list")
    else:
        for i, f in enumerate(features):
            for field in ("id", "title", "status"):
                if field not in f:
                    failures.append(f"feature_list.json: features[{i}] missing '{field}'")
            if f.get("status") not in FEATURE_STATUSES:
                failures.append(f"feature_list.json: features[{i}] status {f.get('status')!r} not in {sorted(FEATURE_STATUSES)}")
        print(f"feature_list: {len(features)} features schema-valid")

    print("==> verify: domain facts schema")
    n_facts = validate_domain_facts(parsed.get(".harness/contracts/domain-facts.json"), failures)
    print(f"domain-facts: {n_facts} facts schema-valid (errors listed below, if any)")

    print("==> verify: tech-debt schema")
    n_debt = validate_tech_debt(parsed.get(".harness/state/tech-debt.json"), failures)
    print(f"tech-debt: {n_debt} items schema-valid (errors listed below, if any)")

    print("==> verify: navigation index schema")
    n_nav = validate_navigation(parsed.get(".harness/contracts/navigation.json"), root, failures)
    print(f"navigation: {n_nav} entries schema-valid (errors listed below, if any)")

    print("==> verify: no fake-pass markers in gate scripts")
    for rel in ("scripts/verify.sh", "scripts/check-policy.sh", "scripts/eval.sh", "scripts/cost-report.sh", "scripts/verify.ps1"):
        p = root / rel
        if p.exists() and "(placeholder)" in p.read_text(encoding="utf-8", errors="replace"):
            failures.append(f"{rel}: still contains '(placeholder)' fake-pass output")

    if failures:
        for f in failures:
            print(f"FAIL: {f}")
        print(f"==> verify: FAIL ({len(failures)} problems)")
        return 1
    print("==> verify: PASS")
    return 0


# --------------------------------------------------------------------------
# policy
# --------------------------------------------------------------------------
SECRET_PATTERNS = [
    ("aws access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("api token (sk-...)", re.compile(r"\bsk-(ant-)?[A-Za-z0-9_-]{20,}")),
    ("github token", re.compile(r"\bgh[posur]_[A-Za-z0-9]{20,}")),
    ("assigned secret", re.compile(r"(?i)\b(password|passwd|api[_-]?key|access[_-]?token|client[_-]?secret)\b\s*[:=]\s*['\"][^'\"]{8,}['\"]")),
]
PATH_PATTERNS = [
    ("absolute windows user path", re.compile(r"[A-Za-z]:\\Users\\[A-Za-z0-9_.-]+\\")),
    ("absolute home path", re.compile(r"/home/[A-Za-z0-9_.-]+/")),
]

POLICY_SKIP_DIRS = {".git", "__pycache__", "node_modules"}
POLICY_TEXT_SUFFIXES = {".md", ".sh", ".ps1", ".py", ".json", ".jsonl", ".yaml", ".yml", ".txt", ""}


def policy_files(root: Path):
    """Files in policy scope: scaffold zones + scripts, excluding bulk research copies."""
    for base in (root / ".harness", root / "scripts", root / "adapters", root / "hooks", root / ".github", root / "tools"):
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file() or p.suffix.lower() not in POLICY_TEXT_SUFFIXES:
                continue
            rel = p.relative_to(root)
            if "contracts/research" in rel.as_posix():
                continue  # vendored course notes: policy scope of the source repo, not the scaffold copy
            if any(part in POLICY_SKIP_DIRS for part in rel.parts):
                continue
            yield p
    for p in sorted(root.glob("*.md")):
        yield p


def check_policy(root: Path) -> int:
    failures: list[str] = []
    print("==> check-policy: start")
    files = list(policy_files(root))
    scanned = 0
    for p in files:
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        scanned += 1
        rel = p.relative_to(root).as_posix()
        for lineno, line in enumerate(text.splitlines(), 1):
            for label, rx in SECRET_PATTERNS:
                for m in rx.finditer(line):
                    if "placeholder" in m.group(0) or "example" in m.group(0).lower() or "<" in m.group(0):
                        continue
                    failures.append(f"{rel}:{lineno}: {label} detected ({m.group(0)[:4]}...)")
            for label, rx in PATH_PATTERNS:
                if rx.search(line):
                    failures.append(f"{rel}:{lineno}: {label}")
    print(f"policy scope: {scanned} text files scanned (vendored research excluded)")
    if failures:
        for f in failures:
            print(f"FAIL: {f}")
        print(f"==> check-policy: FAIL ({len(failures)} problems)")
        return 1
    print("==> check-policy: PASS")
    return 0


# --------------------------------------------------------------------------
# eval
# --------------------------------------------------------------------------
def check_eval(root: Path) -> int:
    failures: list[str] = []
    print("==> eval: start")
    n = validate_golden(root, failures)
    print(f"golden-set: {n} cases validated")

    vg = root / ".harness" / "evals" / "verdict-gates" / "README.md"
    if vg.exists():
        text = vg.read_text(encoding="utf-8").lower()
        for gate in ("refusal", "citation", "metadata", "score"):
            if gate not in text:
                failures.append(f"verdict-gates/README.md: gate '{gate}' not described")
        order = [text.find(g) for g in ("refusal", "citation", "metadata", "score")]
        if order != sorted(order):
            failures.append("verdict-gates/README.md: gates not in refusal -> citation -> metadata -> score order")
    else:
        failures.append("verdict-gates/README.md missing")

    holdout_dir = root / ".harness" / "evals" / "holdout"
    # holdout ids must not leak into the golden set baseline (dir may be absent)
    try:
        golden_ids = {c.get("id") for _, _, c in golden_cases(root)}
    except ValueError:
        golden_ids = set()
    for path in sorted(holdout_dir.glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                hid = json.loads(line).get("id")
                if hid in golden_ids:
                    failures.append(f"holdout/{path.name}: case id {hid!r} also present in golden-set baseline (holdout must be separate)")

    # Skill evals: every case dir under .harness/skills/<name>/evals/ must be
    # self-contained (prompt + criteria grader), deterministic and checkable.
    skills_dir = root / ".harness" / "skills"
    skill_cases = 0
    if skills_dir.exists():
        for case_dir in sorted(skills_dir.glob("*/evals/*")):
            if not case_dir.is_dir():
                continue
            skill_cases += 1
            rel = case_dir.relative_to(root).as_posix()
            if not (case_dir / "prompt.md").exists():
                failures.append(f"{rel}: eval case missing prompt.md")
            if not (case_dir / "graders" / "criteria.md").exists():
                failures.append(f"{rel}: eval case missing graders/criteria.md")
    print(f"skill evals: {skill_cases} cases validated")
    cov_failures = skill_coverage_failures(root)
    failures.extend(cov_failures)
    print(f"skill coverage: {'OK' if not cov_failures else str(len(cov_failures)) + ' uncovered'}")

    if failures:
        for f in failures:
            print(f"FAIL: {f}")
        print(f"==> eval: FAIL ({len(failures)} problems)")
        return 1
    print("==> eval: PASS")
    return 0


# --------------------------------------------------------------------------
# cost / context hygiene report (informational; --strict turns warnings into failures)
# --------------------------------------------------------------------------
def check_cost(root: Path, strict: bool) -> int:
    print("==> cost-report: start")
    failures: list[str] = []
    sizes: dict[str, int] = {}
    all_files = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if ".git" in rel.parts or "__pycache__" in rel.parts:
            continue
        size = p.stat().st_size
        all_files.append((size, rel.as_posix()))
        zone = rel.parts[0] if len(rel.parts) > 1 else "(root)"
        sizes[zone] = sizes.get(zone, 0) + size
    total = sum(sizes.values())
    harness = root / ".harness"
    harness_bytes = sum(p.stat().st_size for p in harness.rglob("*") if p.is_file()) if harness.exists() else 0
    research = harness / "knowledge" / "research"
    research_bytes = sum(p.stat().st_size for p in research.rglob("*") if p.is_file()) if research.exists() else 0

    for zone, size in sorted(sizes.items(), key=lambda kv: -kv[1]):
        print(f"zone {zone}: {size} bytes")
    print(f"total (excl .git): {total} bytes")
    print(f".harness brain: {harness_bytes} bytes (~{harness_bytes // 4} tokens if loaded whole)")
    if harness_bytes:
        share = 100.0 * research_bytes / harness_bytes
        print(f"vendored research share of .harness: {share:.1f}% ({research_bytes} bytes)")
        if share > 50:
            msg = "context hygiene: vendored research exceeds 50% of .harness - exclude it from project context (init defaults exclude it)"
            print(f"WARN: {msg}")
            if strict:
                failures.append(msg)
    print("largest files:")
    for size, rel in sorted(all_files, reverse=True)[:10]:
        print(f"  {size:>9}  {rel}")
    if failures:
        for f in failures:
            print(f"FAIL: {f}")
        print("==> cost-report: FAIL")
        return 1
    print("==> cost-report: PASS")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Super Harness checks (verify/policy/eval/cost)")
    ap.add_argument("command", choices=["verify", "policy", "eval", "cost"])
    ap.add_argument("--root", default=None, help="project root (default: parent of scripts/)")
    ap.add_argument("--strict", action="store_true", help="cost: warnings become failures")
    args = ap.parse_args()
    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parent.parent
    if not (root / ".harness").exists():
        print(f"FAIL: {root} does not look like a super-harness project (no .harness/)")
        return 1
    if args.command == "verify":
        return check_verify(root)
    if args.command == "policy":
        return check_policy(root)
    if args.command == "eval":
        return check_eval(root)
    return check_cost(root, strict=args.strict)


if __name__ == "__main__":
    sys.exit(main())
