import unittest
from pathlib import Path
from policy_checker.checker import check_answer

BASE = Path(__file__).resolve().parents[1]
REFERENCE = (BASE / "examples" / "policy.txt").read_text(encoding="utf-8")


class CheckerTests(unittest.TestCase):
    def test_supported_example(self):
        answer = (BASE / "examples" / "supported_answer.txt").read_text(encoding="utf-8")
        results = check_answer(REFERENCE, answer)
        self.assertTrue(all(item["verdict"] == "supported" for item in results))

    def test_unsupported_example(self):
        answer = (BASE / "examples" / "unsupported_answer.txt").read_text(encoding="utf-8")
        results = check_answer(REFERENCE, answer)
        self.assertTrue(all(item["verdict"] == "unsupported" for item in results))

    def test_mixed_example_contains_partial_or_unsupported_claim(self):
        answer = (BASE / "examples" / "mixed_answer.txt").read_text(encoding="utf-8")
        results = check_answer(REFERENCE, answer)
        verdicts = {item["verdict"] for item in results}
        self.assertIn("supported", verdicts)
        self.assertTrue("partially_supported" in verdicts or "unsupported" in verdicts)


if __name__ == "__main__":
    unittest.main()
