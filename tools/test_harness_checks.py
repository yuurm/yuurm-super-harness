#!/usr/bin/env python3
"""Negative-path unit tests for scripts/harness_checks.py validators.

Positive paths are covered by the gates themselves and by
test_harness_init.py integration tests; these tests pin the refusal
behavior of the riskiest logic (golden-set schemas, secret patterns).

    python3 tools/test_harness_checks.py
"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

CHECKS_PATH = Path(__file__).resolve().parent.parent / "scripts" / "harness_checks.py"
spec = importlib.util.spec_from_file_location("harness_checks", CHECKS_PATH)
hc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hc)


def make_root(tmp: Path, files: dict[str, str]) -> Path:
    golden = tmp / ".harness" / "evals" / "golden-set"
    golden.mkdir(parents=True)
    (tmp / ".harness" / "docs").mkdir(parents=True)
    (tmp / ".harness" / "docs" / "overview.md").write_text("src\n", encoding="utf-8")
    for name, content in files.items():
        (golden / name).write_text(content, encoding="utf-8")
    return tmp


def case_a(cid="E-001", **kw):
    base = {"id": cid, "type": "citation", "prompt": "?", "expected": "!", "source": "overview.md"}
    base.update(kw)
    return json.dumps(base)


def case_b(cid="E-003", verdict="pass", checklist=("a",)):
    return json.dumps({
        "id": cid, "kind": "allocation-review",
        "input": {"intent": "i", "spec": "s", "context": "c"},
        "expected": {"verdict": verdict, "checklist": list(checklist)},
    })


class ValidateGoldenTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="hc-test-"))

    def validate(self, files):
        root = make_root(self.tmp, files)
        failures = []
        n = hc.validate_golden(root, failures)
        return n, failures

    def test_valid_mixed_set_passes(self):
        n, failures = self.validate({
            "E-001-citation.jsonl": case_a() + "\n",
            "E-003-allocation.jsonl": case_b() + "\n",
        })
        self.assertEqual(n, 2)
        self.assertEqual(failures, [])

    def test_duplicate_id_rejected(self):
        _, failures = self.validate({
            "a.jsonl": case_a("E-001") + "\n",
            "b.jsonl": case_a("E-001", type="refusal") + "\n",
        })
        self.assertTrue(any("duplicate" in f for f in failures), failures)

    def test_schema_a_missing_field_rejected(self):
        bad = json.dumps({"id": "E-009", "type": "citation", "prompt": "?", "expected": "!"})
        _, failures = self.validate({"a.jsonl": bad + "\n"})
        self.assertTrue(any("missing 'source'" in f for f in failures), failures)

    def test_schema_a_unknown_source_rejected(self):
        _, failures = self.validate({"a.jsonl": case_a(source="nope.md") + "\n"})
        self.assertTrue(any("not found under .harness" in f for f in failures), failures)

    def test_schema_b_bad_verdict_rejected(self):
        _, failures = self.validate({"a.jsonl": case_b(verdict="maybe") + "\n"})
        self.assertTrue(any("pass|fail" in f for f in failures), failures)

    def test_schema_b_empty_checklist_rejected(self):
        _, failures = self.validate({"a.jsonl": case_b(checklist=[]) + "\n"})
        self.assertTrue(any("checklist" in f for f in failures), failures)

    def test_unknown_schema_rejected(self):
        _, failures = self.validate({"a.jsonl": json.dumps({"id": "E-000"}) + "\n"})
        self.assertTrue(any("unknown case schema" in f for f in failures), failures)

    def test_invalid_json_rejected(self):
        _, failures = self.validate({"a.jsonl": "{not json\n"})
        self.assertTrue(any("invalid JSON" in f for f in failures), failures)


class SecretPatternTest(unittest.TestCase):
    def assert_caught(self, text):
        hits = [label for label, rx in hc.SECRET_PATTERNS if rx.search(text)]
        self.assertTrue(hits, f"no secret pattern caught: {text!r}")

    def test_aws_key(self):
        self.assert_caught("key = AKIAIOSFODNN7EXAMPLE")

    def test_private_key_header(self):
        # built by concatenation so the sample itself does not trip the policy gate
        self.assert_caught("-----BEGIN " + "RSA PRIVATE" + " KEY-----")

    def test_sk_token(self):
        self.assert_caught("sk-" + "a" * 24)

    def test_assigned_password(self):
        self.assert_caught("pass" + 'word = "super' + 'secretvalue"')

    def test_plain_words_not_flagged(self):
        for benign in ("the password policy is strict", "apiTokenName = compute()"):
            hits = [label for label, rx in hc.SECRET_PATTERNS if rx.search(benign)]
            self.assertEqual(hits, [], benign)


class SkillCoverageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="hc-cov-"))
        self.skills = self.tmp / ".harness" / "skills"
        self.skills.mkdir(parents=True)

    def make_skill(self, name, with_eval=False, with_skill_md=True):
        d = self.skills / name
        d.mkdir(parents=True)
        if with_skill_md:
            (d / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")
        if with_eval:
            case = d / "evals" / "case1" / "graders"
            case.mkdir(parents=True)
            (d / "evals" / "case1" / "prompt.md").write_text("p\n", encoding="utf-8")
            (case / "criteria.md").write_text("c\n", encoding="utf-8")

    def test_missing_evals_flagged(self):
        self.make_skill("bare")
        failures = hc.skill_coverage_failures(self.tmp)
        self.assertTrue(any("bare" in f and "no eval cases" in f for f in failures), failures)

    def test_skill_with_eval_passes(self):
        self.make_skill("covered", with_eval=True)
        self.assertEqual(hc.skill_coverage_failures(self.tmp), [])

    def test_dir_without_skill_md_exempt(self):
        self.make_skill("pointer-only", with_skill_md=False)
        self.assertEqual(hc.skill_coverage_failures(self.tmp), [])


class DomainFactsTest(unittest.TestCase):
    def validate(self, facts):
        failures: list[str] = []
        hc.validate_domain_facts({"facts": facts}, failures)
        return failures

    def test_doc_without_source_flagged(self):
        failures = self.validate([
            {"id": "DF-001", "claim": "x", "scope": "s", "status": "DOC",
             "source": "", "verified_at": "2026-01-01"}])
        self.assertTrue(any("requires a non-empty 'source'" in f for f in failures), failures)

    def test_unverified_without_trigger_flagged(self):
        failures = self.validate([
            {"id": "DF-002", "claim": "x", "scope": "s", "status": "UNVERIFIED"}])
        self.assertTrue(any("requires a 'decay_trigger'" in f for f in failures), failures)

    def test_duplicate_id_and_bad_status_flagged(self):
        failures = self.validate([
            {"id": "DF-001", "claim": "x", "scope": "s", "status": "OTHER"},
            {"id": "DF-001", "claim": "y", "scope": "s", "status": "ARCH"}])
        self.assertTrue(any("duplicate fact id" in f for f in failures), failures)
        self.assertTrue(any("not in" in f and "OTHER" in f for f in failures), failures)

    def test_valid_facts_pass(self):
        failures = self.validate([
            {"id": "DF-001", "claim": "x", "scope": "s", "status": "DOC",
             "source": "contracts/x.md", "verified_at": "2026-01-01"},
            {"id": "DF-002", "claim": "y", "scope": "s", "status": "UNVERIFIED",
             "decay_trigger": "TD-001 completes"}])
        self.assertEqual(failures, [])


class TechDebtTest(unittest.TestCase):
    def validate(self, items):
        failures: list[str] = []
        hc.validate_tech_debt({"items": items}, failures)
        return failures

    def test_missing_trigger_or_question_flagged(self):
        failures = self.validate([
            {"id": "TD-001", "title": "x", "area": "evals", "status": "open",
             "priority": "next", "research_question": "q"}])
        self.assertTrue(any("missing 'trigger'" in f for f in failures), failures)

    def test_duplicate_id_and_bad_enums_flagged(self):
        failures = self.validate([
            {"id": "TD-001", "title": "x", "area": "evals", "status": "someday",
             "priority": "whenever", "research_question": "q", "trigger": "t"},
            {"id": "TD-001", "title": "y", "area": "evals", "status": "open",
             "priority": "now", "research_question": "q", "trigger": "t"}])
        self.assertTrue(any("duplicate item id" in f for f in failures), failures)
        self.assertTrue(any("status" in f and "someday" in f for f in failures), failures)

    def test_valid_items_pass(self):
        failures = self.validate([
            {"id": "TD-001", "title": "x", "area": "evals", "status": "open",
             "priority": "next", "research_question": "q", "trigger": "t",
             "linked": ["R6"]}])
        self.assertEqual(failures, [])


class NavigationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="hc-nav-"))
        (self.tmp / "exists.md").write_text("x\n", encoding="utf-8")

    def validate(self, entries):
        failures: list[str] = []
        hc.validate_navigation({"entries": entries}, self.tmp, failures)
        return failures

    def test_dead_pointer_flagged(self):
        failures = self.validate([
            {"id": "nav-1", "path": "missing.md", "kind": "navigator"}])
        self.assertTrue(any("dead pointer" in f for f in failures), failures)

    def test_duplicate_id_and_bad_kind_flagged(self):
        failures = self.validate([
            {"id": "nav-1", "path": "exists.md", "kind": "portal"},
            {"id": "nav-1", "path": "exists.md", "kind": "index"}])
        self.assertTrue(any("duplicate entry id" in f for f in failures), failures)
        self.assertTrue(any("kind" in f and "portal" in f for f in failures), failures)

    def test_live_entries_pass(self):
        failures = self.validate([
            {"id": "nav-1", "path": "exists.md", "kind": "navigator"},
            {"id": "nav-2", "path": ".", "kind": "codegraph"}])
        self.assertEqual(failures, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
