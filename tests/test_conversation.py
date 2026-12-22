"""Run with:  python -m unittest discover tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from conversation import is_goodbye, trim_history


class TestIsGoodbye(unittest.TestCase):
    def test_goodbye_variants(self):
        for text in ("goodbye", "Bye!", " hang up ", "STOP", "that's all"):
            self.assertTrue(is_goodbye(text), text)

    def test_normal_speech_is_not_goodbye(self):
        for text in ("hello", "tell me a joke", "stop by tomorrow", ""):
            self.assertFalse(is_goodbye(text), text)


class TestTrimHistory(unittest.TestCase):
    def _history(self, turns):
        history = []
        for i in range(turns):
            history.append({"role": "user", "content": f"q{i}"})
            history.append({"role": "assistant", "content": f"a{i}"})
        return history

    def test_short_history_unchanged(self):
        history = self._history(3)
        self.assertEqual(trim_history(history, max_turns=20), history)

    def test_long_history_trimmed_to_user_boundary(self):
        trimmed = trim_history(self._history(30), max_turns=5)
        self.assertLessEqual(len(trimmed), 10)
        self.assertEqual(trimmed[0]["role"], "user")
        self.assertEqual(trimmed[-1]["content"], "a29")


if __name__ == "__main__":
    unittest.main()
