#!/usr/bin/env python3
"""Smoke tests for harness_init.py: generated project must pass its own gates.

    python3 tools/test_harness_init.py
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
INIT = TOOLS / "harness_init.py"


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


class HarnessInitTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="harness-init-test-"))
        self.dest = self.tmp / "my-project"

    def init(self, *extra):
        return run([sys.executable, str(INIT), str(self.dest), "--name", "my-project", *extra])

    def test_generated_project_passes_gates(self):
        res = self.init("--adapters", "claude-code,codex-cli,cursor,copilot")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        for rel in (
            "AGENTS.md", "CLAUDE.md", ".cursorrules", ".github/muse-instructions.md",
            ".harness/AGENTS.md", ".harness/state/feature_list.json",
            ".harness/state/session-handoff.md", ".harness/templates/spec.md",
            "scripts/harness_checks.py", "scripts/verify.sh",
            "hooks/commit-msg", ".harness/adapters/README-adapters.md", ".github/workflows/verify.yml",
        ):
            self.assertTrue((self.dest / rel).exists(), f"missing {rel}")
        self.assertIn("my-project", (self.dest / "AGENTS.md").read_text(encoding="utf-8"))
        # canonical skills materialized into the claude-code adapter format
        self.assertTrue((self.dest / ".claude/skills/gatekeeper/SKILL.md").exists())
        # claude-code settings: Stop hook runs the verify gate (tunable project default)
        import json as _json
        claude_settings = _json.loads((self.dest / ".claude/settings.json").read_text(encoding="utf-8"))
        stop_cmds = [h["command"] for e in claude_settings["hooks"]["Stop"] for h in e["hooks"]]
        self.assertTrue(any("verify.sh" in c for c in stop_cmds), stop_cmds)
        # cursor modern rules path alongside legacy .cursorrules
        self.assertTrue((self.dest / ".cursor/rules/super-harness.mdc").exists())
        self.assertTrue((self.dest / ".harness/skills/codebase-study/audit-template.md").exists())
        # vendored course research excluded by default
        self.assertFalse((self.dest / ".harness/contracts/research").exists())
        for gate in ("verify", "policy", "eval"):
            res = run([sys.executable, str(self.dest / "scripts/harness_checks.py"), gate])
            self.assertEqual(res.returncode, 0, f"{gate}:\n{res.stdout}\n{res.stderr}")

    def test_new_adapters_wiring(self):
        import json
        res = self.init("--adapters", "opencode,qwen-code,zcode,deepseek-harness")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        # opencode: config parses and every declared instruction file exists
        cfg = json.loads((self.dest / "opencode.json").read_text(encoding="utf-8"))
        self.assertIn("AGENTS.md", cfg["instructions"])
        for rel in cfg["instructions"]:
            self.assertTrue((self.dest / rel).exists(), f"opencode instructions -> missing {rel}")
        # qwen-code: thin pointer present (AGENTS.md itself is auto-loaded by Qwen)
        self.assertTrue((self.dest / "QWEN.md").exists())
        self.assertTrue((self.dest / "AGENTS.md").exists())  # zcode entry (only file it reads)
        # zcode: canonical skills materialized into shared .agents/skills/
        self.assertTrue((self.dest / ".agents/skills/gatekeeper/SKILL.md").exists())
        self.assertTrue((self.dest / ".opencode/skills/gatekeeper/SKILL.md").exists())
        for gate in ("verify", "policy", "eval"):
            res = run([sys.executable, str(self.dest / "scripts/harness_checks.py"), gate])
            self.assertEqual(res.returncode, 0, f"{gate}:\n{res.stdout}\n{res.stderr}")

    def test_pi_code_wiring(self):
        res = self.init("--adapters", "pi-code")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertTrue((self.dest / "AGENTS.md").exists())  # Pi reads it natively
        self.assertTrue((self.dest / ".agents/skills/gatekeeper/SKILL.md").exists())
        res = run([sys.executable, str(self.dest / "scripts/harness_checks.py"), "verify"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_git_hooks_wiring(self):
        import shutil as _sh
        if not _sh.which("bash"):
            self.skipTest("bash not available")
        res = self.init()
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        for rel in ("hooks/pre-commit", "hooks/pre-push", "scripts/install-hooks.sh"):
            self.assertTrue((self.dest / rel).exists(), rel)
        # relative paths: WSL bash cannot take Windows absolute paths as arguments
        (self.dest / "good-msg.txt").write_text("feat(hooks): wire gates\n", encoding="utf-8")
        (self.dest / "bad-msg.txt").write_text("wip stuff\n", encoding="utf-8")
        r1 = run(["bash", "hooks/commit-msg", "good-msg.txt"], cwd=self.dest)
        r2 = run(["bash", "hooks/commit-msg", "bad-msg.txt"], cwd=self.dest)
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        self.assertNotEqual(r2.returncode, 0)

    def test_refuses_non_empty_without_force(self):
        self.assertEqual(self.init().returncode, 0)
        second = self.init()
        self.assertNotEqual(second.returncode, 0)
        self.assertIn("not empty", second.stdout + second.stderr)

    def test_with_research_included_on_request(self):
        # research copies are no longer kept in this repo; the flag is a no-op
        # when the source folder is absent (fresh clones) and copies when present.
        res = self.init("--with-research")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        src = Path(__file__).resolve().parent.parent / ".harness" / "knowledge" / "research"
        if src.exists():
            self.assertTrue((self.dest / ".harness/contracts/research").exists())

    def test_dry_run_writes_nothing(self):
        res = run([sys.executable, str(INIT), str(self.dest), "--dry-run"])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertFalse(self.dest.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
