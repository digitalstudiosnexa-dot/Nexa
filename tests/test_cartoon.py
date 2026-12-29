import copy
import unittest

from cartoon_assets import ACTIONS, CHARACTERS, EFFECTS, PLACES, PLANT, PROPS, VEHICLES
from cartoon_story import OUTDOOR, SAMPLE, check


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


class Props(unittest.TestCase):
    def test_held_items_go_with_simple_actions_only(self):
        story = copy.deepcopy(SAMPLE)
        story["beats"][0]["prop"] = next(iter(PROPS))
        self.assertIn("prop", check(story)["beats"][0])
        story["beats"][0]["action"] = next(iter(ACTIONS))
        with self.assertRaises(ValueError):
            check(story)


class Extras(unittest.TestCase):
    def story(self, **extra):
        story = copy.deepcopy(SAMPLE)
        story["beats"][1].update(extra)
        return story

    @unittest.skipUnless(len(CHARACTERS) > 1, "needs two characters")
    def test_one_guest_per_skit(self):
        first, second = list(CHARACTERS)[:2]
        self.assertEqual(check(self.story(speaker=first))["beats"][1]["speaker"], first)
        story = self.story(speaker=first)
        story["beats"].insert(1, {"speaker": second, "action": "talk", "line": "እሺ።"})
        with self.assertRaises(ValueError):
            check(story)

    @unittest.skipUnless(VEHICLES and OUTDOOR, "needs a vehicle and an outdoor place")
    def test_vehicles_only_drive_outdoors(self):
        story = self.story(vehicle=next(iter(VEHICLES)))
        with self.assertRaises(ValueError):          # the sample is in a living room
            check(story)
        story["setting"] = OUTDOOR[0]
        self.assertIn("vehicle", check(story)["beats"][1])


class FakePen:
    """Accepts every drawing call, so assets can be tried without Pillow."""

    def __getattr__(self, name):
        if name not in ("line", "poly", "oval", "box", "limb"):
            raise AttributeError(name)
        return lambda *args: None


class Library(unittest.TestCase):
    def test_every_asset_draws(self):
        pen = FakePen()
        for kind in (PLACES, PROPS, ACTIONS, PLANT, CHARACTERS, VEHICLES, EFFECTS):
            for name, asset in kind.items():
                with self.subTest(name):
                    self.assertTrue(asset.DESCRIPTION)
                    if kind is PLACES:
                        asset.draw(pen)
                    elif kind is PROPS:
                        asset.draw(pen, 100, 900)
                    elif kind is ACTIONS:
                        self.assertEqual(len(asset.arms(300, 1000, 1, 1, 0.5)), 3)
                        getattr(asset, "extra", lambda *a: None)(pen, 245, 820, 0.5)
                    elif kind is CHARACTERS:
                        self.assertEqual(len(asset.VOICE), 2)
                        for mood in ("normal", "shocked"):
                            asset.draw(pen, 1150, 1390, 0.6, mood, 0.5)
                    elif kind is VEHICLES:
                        asset.draw(pen, 500, 1245, 0.5)
                    elif kind is EFFECTS:
                        asset.draw(pen, 0.5)
                    else:
                        getattr(asset, "extra", lambda *a: None)(pen, 540, 1180, 0.5, 1.0)


if __name__ == "__main__":
    unittest.main()
