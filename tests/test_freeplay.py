import datetime
import json
import math
import re
import shutil
import struct
import tempfile
import unittest
from pathlib import Path

import choreo
import freeplay
import trend

ROOT = Path(__file__).resolve().parent.parent
POSE_SOURCE = (ROOT / "actor.py").read_text() + (ROOT / "free_scene.py").read_text()


def story(items, place="yard"):
    moves = ["drops_in", "discover", "inspect", "push", "sit_on", "chase", "grows", "multiply",
             "spins", "ride", "falls_on", "shrug", "stand_on", "celebrate"]
    return {"title": "Test", "place": place, "mood": "day",
            "beats": [{"move": m, "item": items, "line": "You try something."} for m in moves]}


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "assets", self.root / "assets")

    def tearDown(self):
        self.temp.cleanup()

    def test_new_upload_is_used_without_editing_anything(self):
        header = json.dumps({"asset": {"extras": {"title": "Dog", "author": "Sam", "license": "CC-BY-4.0",
                                                "source": "https://example.com/dog"}}}).encode()
        (self.root / "assets/big_red_dog (1).glb").write_bytes(
            b"glTF" + struct.pack("<IIII", 2, 20 + len(header), len(header), 0x4E4F534A) + header)
        items = freeplay.load_items(self.root)
        self.assertEqual(items["big_red_dog"]["file"], "big_red_dog (1).glb")
        self.assertFalse(items["big_red_dog"]["size_known"])
        lines, unknown = freeplay.credit_lines(["big_red_dog", "chair"], items, self.root)
        self.assertEqual(len(lines), 1)                      # chair is already in credits.txt
        self.assertIn("Sam", lines[0])
        self.assertEqual(unknown, [])

    def test_world_models_are_not_story_items(self):
        files = {i["file"] for i in freeplay.load_items(self.root).values()}
        for name in ("tree_animate.glb", "farm_house.glb", "dewalt_leafblower.glb"):
            self.assertNotIn(name, files)

    def test_broken_glb_is_reported_as_uncredited(self):
        (self.root / "assets/thing.glb").write_bytes(b"not a model at all, sorry")
        items = freeplay.load_items(self.root)
        self.assertEqual(freeplay.credit_lines(["thing"], items, self.root), ([], ["thing.glb"]))


class StoryTests(unittest.TestCase):
    def setUp(self):
        self.items = freeplay.load_items(ROOT)

    def test_good_story_passes(self):
        self.assertEqual(freeplay.check(story("chair"), self.items, [])["main"], "chair")

    def test_same_item_as_last_time_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "another main item"):
            freeplay.check(story("chair"), self.items, [("Old", "chair", "push")])

    def test_move_must_fit_the_size(self):
        bad = story("kite")
        bad["beats"][0]["move"] = "carry"                     # 2.8 m is too big to carry
        with self.assertRaisesRegex(ValueError, "size"):
            freeplay.check(bad, self.items, [])

    def test_gemini_is_told_what_to_fix(self):
        prompts, replies = [], [{"place": "moon"}, story("chair")]

        def ask(key, model, prompt):
            prompts.append(prompt)
            return replies.pop(0)

        freeplay.write_story("key", self.items, ask=ask, wait=0)
        self.assertIn("rejected", prompts[1])

    def test_old_history_lines_still_load(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "history.txt"
            path.write_text("The stuck kite\nNew one | main=chair | opens=push\n")
            self.assertEqual(freeplay.read_history(path),
                             [("The stuck kite", None, None), ("New one", "chair", "push")])

    def test_video_takes_the_idea_dated_for_today(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "theme.txt"
            path.write_text("date: 2026-12-28\nfirst\n---\ndate: 2026-12-29\nsecond\n")
            self.assertIn("second", freeplay.todays_idea(path, datetime.date(2026, 12, 29)))
            self.assertIn("invent", freeplay.todays_idea(path, datetime.date(2027, 1, 5)))

    def test_request_has_deadline_and_existing_stand_in(self):
        idea = {"title": "t", "niche": "n", "why": "w", "lines": ["a"],
                "models": [{"name": "Holiday Star", "use_instead": "kite"}]}
        text = trend.message(idea, datetime.date(2026, 12, 28), ["chair", "kite"])
        self.assertIn("UPLOAD BY Mon 28 Dec, 10:00 AM Addis", text)
        self.assertIn("holiday_star.glb", text)
        self.assertIn("your kite is used", text)

    def test_scenery_models_can_star(self):
        for name in ("ladder", "fence", "car"):
            self.assertTrue(self.items[name]["file"])

    def test_code_drawn_item_cannot_lead_while_real_models_exist(self):
        with self.assertRaisesRegex(ValueError, "drawn by code"):
            freeplay.check(story("leaf_blower"), {**self.items, "leaf_blower": {
                **self.items["leaf_blower"], "size": 1.0}}, [])


    def test_amharic_story_must_be_in_amharic(self):
        with self.assertRaisesRegex(ValueError, "Ethiopic"):
            freeplay.check(story("chair"), self.items, [], "am")
        amharic = story("chair")
        for beat in amharic["beats"]:
            beat.update(line="ወንበር አገኘህ።", english="You found a chair.")
        self.assertEqual(freeplay.check(amharic, self.items, [], "am")["english"][0], "You found a chair.")


class MoveTests(unittest.TestCase):
    def test_every_move_at_every_size(self):
        for name, (_, seconds, low, high) in freeplay.MOVES.items():
            for size in (max(low, 0.15), min(high, 4.0)):
                dims = {"a": (size, size * 0.6, size * 0.7)}
                beats = [{"action": name, "item": "a", "frames": round(seconds * 24)}] * 2
                for state in choreo.timeline_states(beats, dims):
                    for t in (0, 0.2, 0.5, 0.7, 1):
                        shot, _ = choreo.play(name, "a", state, dims, t, seconds)
                        with self.subTest(move=name, size=size, t=t):
                            man, camera = shot["man"], shot["camera"]
                            numbers = [*man["pos"], *camera["pos"], *camera["target"]]
                            self.assertTrue(all(math.isfinite(n) for n in numbers))
                            self.assertLessEqual(abs(man["pos"][0]), choreo.LIMIT + 1.5)
                            self.assertGreater(camera["pos"][2], 0.2)
                            self.assertLess(camera["pos"][1], man["pos"][1])
                            self.assertLessEqual(len(shot["copies"]), 14)
                            for pose in man["pose"][:2]:
                                self.assertRegex(POSE_SOURCE, rf'"{re.escape(pose)}":')

    def test_item_that_flew_away_stays_gone_until_it_drops_in(self):
        dims = {"a": (1, 1, 1), "b": (1, 1, 1)}
        beats = [{"action": "flies_away", "item": "a", "frames": 96},
                 {"action": "discover", "item": "b", "frames": 96},
                 {"action": "drops_in", "item": "a", "frames": 96}]
        states = choreo.timeline_states(beats, dims)
        self.assertFalse(states[1]["items"]["a"]["visible"])
        self.assertFalse(states[2]["items"]["a"]["visible"])


if __name__ == "__main__":
    unittest.main()
