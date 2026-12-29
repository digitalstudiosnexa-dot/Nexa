import copy
import unittest

from cartoon_story import SAMPLE, check


class SkitRules(unittest.TestCase):
    def broken(self, change):
        story = copy.deepcopy(SAMPLE)
        change(story)
        with self.assertRaises(ValueError):
            check(story)

    def test_sample_passes(self):
        self.assertEqual(len(check(SAMPLE)["beats"]), 3)

    def test_rejects_what_cannot_be_drawn(self):
        self.broken(lambda s: s.update(setting="moon"))
        self.broken(lambda s: s["beats"][0].update(speaker="dog"))
        self.broken(lambda s: s["beats"][0].update(action="fly"))
        self.broken(lambda s: s["beats"][0].update(action="leave"))

    def test_lines_must_be_amharic(self):
        self.broken(lambda s: s["beats"][0].update(line="Hello there."))

    def test_plant_speaks_last(self):
        self.broken(lambda s: s["beats"].reverse())
        self.broken(lambda s: s["beats"].pop())

    def test_grown_plant_cannot_leave(self):
        self.broken(lambda s: s["beats"].insert(2, {"speaker": "plant", "action": "grow", "line": "እሺ።"}))


if __name__ == "__main__":
    unittest.main()
