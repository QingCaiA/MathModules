import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from premise_audit import DATA, audit, load, template, unique, validate


class PremiseAudit(unittest.TestCase):
    def setUp(self):
        self.scan = load(DATA / "premise_scan.json")
        self.review = load(DATA / "premise_review.json")

    def test_local_counts(self):
        page = audit(self.scan, self.review)
        self.assertEqual(page["summary"], {
            "applications": 6, "targets": 5, "discharged": 1, "special": 1,
            "expanded": 1, "remaining": 9, "pending": 1,
            "by_tool": {"Walkthrough.combine": 5, "Walkthrough.start": 1},
        })
        constructed = page["results"][1]
        self.assertEqual(constructed["discharged"][0]["term"]["head"], "And.intro")
        self.assertEqual(constructed["special"][0]["term"]["head"], "True.intro")
        self.assertFalse(page["results"][0]["discharged"])

    def test_same_tool_shared_but_no_effect_propagation(self):
        page = audit(self.scan, self.review, "shared", "relay", compact=True)
        self.assertEqual(page["summary"]["applications"], 5)
        self.assertEqual(page["summary"]["discharged"], 1)
        self.assertFalse(page["results"][0]["discharged"])
        self.assertNotIn("term", page["results"][0]["remaining"][0])
        self.assertNotIn("Walkthrough.start", page["summary"]["by_tool"])

    def test_two_calls_are_distinct(self):
        calls = audit(self.scan, self.review, "calls", "twice")
        self.assertEqual([r["occurrence"] for r in calls["results"]], [1, 2])
        self.assertEqual(calls["summary"]["targets"], 1)
        self.review["reviews"][2]["applications"].reverse()
        self.assert_invalid()

    def test_boundary_is_not_an_inferred_contradiction(self):
        case = audit(self.scan, self.review, "boundaries", "without-right")
        self.assertEqual(case["total"], 1)
        self.assertIn("preserves", case["results"][0])
        page = audit(self.scan, self.review, query="without-right")
        self.assertEqual(page["summary"]["pending"], 1)
        self.assertEqual(page["summary"]["discharged"], 0)
        self.review["boundaries"].clear()
        self.assert_invalid()

    def assert_invalid(self):
        with self.assertRaises(ValueError):
            audit(self.scan, self.review)

    def test_unfilled_template_is_not_a_review(self):
        self.review = template(self.scan)
        self.assert_invalid()

    def test_direct_transfer_is_not_discharged(self):
        note = self.review["reviews"][0]["applications"][0]["slots"]["3"]
        note["kind"] = "built"
        self.assert_invalid()
        note["kind"] = "kept"
        note["argument"] = "hq"
        self.assert_invalid()

    def test_partial_application_retains_unsupplied_proof(self):
        note = self.review["reviews"][3]["applications"][0]["slots"]["4"]
        self.assertEqual(note["argument"], "未传入")
        note["kind"] = "built"
        self.assert_invalid()

    def test_no_mixing_with_expanded_or_special(self):
        expanded = self.review["reviews"][4]["applications"][0]["slots"]["4"]
        expanded["kind"] = "kept"
        self.assert_invalid()
        expanded["kind"] = "expanded"
        self.review["reviews"][1]["applications"][0]["slots"]["3"]["kind"] = "special"
        self.assert_invalid()

    def test_missing_slot_or_false_data_slot(self):
        slots = self.review["reviews"][0]["applications"][0]["slots"]
        note = slots.pop("4")
        self.assert_invalid()
        slots["4"] = slots["2"] = note
        self.assert_invalid()

    def test_duplicate_calls_and_inconsistent_theorem_rejected(self):
        with self.assertRaises(ValueError):
            validate(self.scan + self.scan[:1])
        self.scan[1]["params"][2]["type"] = "False"
        with self.assertRaises(ValueError):
            validate(self.scan)

    def test_drift_in_unused_row_rejects_whole_batch(self):
        self.scan[-1]["applications"][0][3]["term"] = "changed"
        with self.assertRaises(ValueError):
            audit(self.scan, self.review, "shared", "relay")

    def test_duplicate_keys_and_invalid_scan(self):
        with self.assertRaises(ValueError):
            json.loads('{"3": 1, "3": 2}', object_pairs_hook=unique)
        for broken in [None, [], [{}], [None], {"caller": "fake"}]:
            with self.assertRaises(ValueError):
                validate(broken)

    def test_compact_preserves_raw_inputs(self):
        before = copy.deepcopy((self.scan, self.review))
        audit(self.scan, self.review, compact=True)
        self.assertEqual(before, (self.scan, self.review))

    def test_cli(self):
        def run(*args):
            return subprocess.run([sys.executable, "-B", "-X", "utf8",
                                   str(Path(__file__).with_name("premise_audit.py")), *args],
                                  cwd=DATA, capture_output=True, timeout=20)
        self.assertEqual(run("--scan", "premise_scan.json").returncode, 2)
        self.assertEqual(run("--template", "--compact").returncode, 2)
        result = run("--scan", "premise_scan.json", "--review", "premise_review.json",
                     "--mode", "calls", "twice")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["summary"]["applications"], 2)
