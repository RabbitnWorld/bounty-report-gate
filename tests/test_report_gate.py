import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from report_gate import evaluate  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


class TestExamples(unittest.TestCase):
    def test_ready_example_passes_every_check(self):
        text = (ROOT / "examples" / "ready-report.md").read_text(encoding="utf-8")
        result = evaluate(text)
        self.assertTrue(result.ready, [c.name for c in result.checks if not c.passed])
        self.assertEqual(result.score, len(result.checks))

    def test_weak_example_fails_every_check(self):
        text = (ROOT / "examples" / "weak-report.md").read_text(encoding="utf-8")
        result = evaluate(text)
        self.assertFalse(result.ready)
        self.assertEqual(result.score, 0)

    def test_empty_draft_is_not_ready(self):
        result = evaluate("")
        self.assertFalse(result.ready)
        self.assertEqual(result.score, 0)


class TestIndividualChecks(unittest.TestCase):
    def test_impact_needs_numbers_not_adjectives(self):
        text = "# Report\n\n## Impact\nThis is very critical and severe.\n"
        result = evaluate(text)
        impact = next(c for c in result.checks if c.name == "Impact")
        self.assertFalse(impact.passed)

    def test_novelty_accepts_duplicate_distance_statement(self):
        text = "# Report\n\nDuplicate check: not a duplicate of the 2025 audit finding.\n"
        result = evaluate(text)
        novelty = next(c for c in result.checks if c.name == "Novelty")
        self.assertTrue(novelty.passed)


if __name__ == "__main__":
    unittest.main()
