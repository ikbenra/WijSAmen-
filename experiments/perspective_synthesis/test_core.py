import unittest
from core import Review, synthesize

class SynthesisTests(unittest.TestCase):
    def test_diversity(self):
        result = synthesize([Review("utility", frozenset({"shared","speed"}), frozenset()),
                             Review("safety", frozenset({"shared","privacy"}), frozenset())])
        self.assertEqual(result["common"], ["shared"])
        self.assertEqual(result["distinct"]["safety"], ["privacy"])
        self.assertEqual(result["status"], "candidate")

    def test_veto(self):
        self.assertEqual(synthesize([Review("a", frozenset({"x"}), frozenset()),
                                    Review("b", frozenset({"x"}), frozenset({"risk"}), True)])["status"], "blocked")

    def test_disagreement(self):
        self.assertEqual(synthesize([Review("a", frozenset({"x"}), frozenset()),
                                    Review("b", frozenset({"y"}), frozenset())])["status"], "review_required")

if __name__ == "__main__":
    unittest.main()
