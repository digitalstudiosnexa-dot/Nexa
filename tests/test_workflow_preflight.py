import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

import workflow_preflight


class WorkflowPreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for filename in workflow_preflight.CODE_FILES:
            path = self.root / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("test", encoding="utf-8")
        assets = self.root / "assets"
        assets.mkdir(exist_ok=True)
        for filename in (
            "free_-_skybox_basic_sky.glb",
            "tree_animate.glb",
            "generic_passenger_car_pack (1).glb",
            "man_in_white_test.glb",
            "farm_house.glb",
            "wooden_fence.glb",
            "ladder_metallic_tool.glb",
        ):
            (assets / filename).write_bytes(b"glb")
        with ZipFile(assets / "Grass004_1K-JPG.zip", "w") as archive:
            archive.writestr("Grass004_1K-JPG_Color.jpg", "color")
            archive.writestr("Grass004_1K-JPG_NormalGL.jpg", "normal")
        (assets / "credits.txt").write_text("model attribution\n", encoding="utf-8")
        self.write_catalog({
            "story_items": {
                "robot": {
                    "name": "small robot",
                    "file": "robot.glb",
                    "fallback": "generic_prop",
                    "height": 1.2,
                    "rotation_degrees": [0, 0, 0],
                    "tether": False,
                }
            }
        })
        self.env = {"TOKEN": "test-token", "CHAT": "test-chat", "GEMINI_API_KEY": "test-key"}

    def tearDown(self):
        self.temp.cleanup()

    def write_catalog(self, data):
        (self.root / "assets/catalog.json").write_text(json.dumps(data), encoding="utf-8")

    def validate(self, stage="plan", make="video", story="daily"):
        return workflow_preflight.validate(self.root, stage, make, story, self.env)

    def test_missing_required_asset_fails_with_expected_path(self):
        (self.root / "assets/farm_house.glb").unlink()
        errors, _ = self.validate()
        self.assertTrue(any("assets/farm_house.glb" in error for error in errors), errors)

    def test_empty_required_asset_fails_preflight(self):
        (self.root / "assets/farm_house.glb").write_bytes(b"")
        errors, _ = self.validate()
        self.assertTrue(any("Required house model is empty" in error for error in errors), errors)

    def test_missing_required_script_fails_before_work_starts(self):
        (self.root / "rig.py").unlink()
        errors, _ = self.validate()
        self.assertTrue(any("Missing required workflow file: rig.py" in error for error in errors), errors)

    def test_multiple_required_asset_versions_are_ambiguous(self):
        (self.root / "assets/farm_house_v2.glb").touch()
        errors, _ = self.validate()
        self.assertTrue(any("Ambiguous house model" in error for error in errors), errors)

    def test_missing_catalog_model_uses_declared_fallback(self):
        errors, notices = self.validate()
        self.assertEqual(errors, [])
        self.assertTrue(any("generic_prop fallback" in notice for notice in notices), notices)

    def test_reused_catalog_filename_is_rejected(self):
        self.write_catalog({
            "story_items": {
                "robot": {"name": "robot", "file": "robot.glb", "fallback": "generic_prop"},
                "android": {"name": "android", "file": "robot.glb", "fallback": "generic_prop"},
            }
        })
        errors, _ = self.validate()
        self.assertTrue(any("Duplicate catalog model reference" in error for error in errors), errors)

    def test_duplicate_catalog_json_key_is_rejected(self):
        (self.root / "assets/catalog.json").write_text(
            '{"story_items":{"robot":{},"robot":{}}}', encoding="utf-8"
        )
        errors, _ = self.validate()
        self.assertTrue(any("duplicate JSON key 'robot'" in error for error in errors), errors)

    def test_two_catalog_model_versions_are_rejected(self):
        (self.root / "assets/robot.glb").touch()
        (self.root / "assets/robot_v2.glb").touch()
        errors, _ = self.validate()
        self.assertTrue(any("Ambiguous versions for catalog item 'robot'" in error for error in errors), errors)

    def test_missing_downloaded_voice_model_fails_runtime_preflight(self):
        errors, _ = self.validate(stage="runtime")
        self.assertTrue(any("kokoro-v1.0.onnx" in error for error in errors), errors)
        self.assertTrue(any("voices-v1.0.bin" in error for error in errors), errors)

    def test_join_fails_early_when_a_rendered_frame_is_missing(self):
        (self.root / "plan.json").write_text(
            json.dumps({"total": 2, "fps": 24, "beats": [{"action": "a"}, {"action": "b"}]}),
            encoding="utf-8",
        )
        (self.root / "voice.wav").write_bytes(b"audio")
        out = self.root / "out"
        out.mkdir()
        (out / "00000.jpg").write_bytes(b"frame")
        errors, _ = self.validate(stage="join")
        self.assertTrue(any("out/00001.jpg" in error for error in errors), errors)

    def test_join_passes_when_all_video_frames_are_present(self):
        (self.root / "plan.json").write_text(
            json.dumps({"total": 2, "fps": 24, "beats": [{"action": "a"}, {"action": "b"}]}),
            encoding="utf-8",
        )
        (self.root / "voice.wav").write_bytes(b"audio")
        out = self.root / "out"
        out.mkdir()
        for frame in range(2):
            (out / f"{frame:05d}.jpg").write_bytes(b"frame")
        errors, _ = self.validate(stage="join")
        self.assertEqual(errors, [])

    def test_preview_requires_one_picture_per_story_beat(self):
        (self.root / "plan.json").write_text(
            json.dumps({"total": 2, "fps": 24, "beats": [{"action": "a"}, {"action": "b"}]}),
            encoding="utf-8",
        )
        (self.root / "voice.wav").write_bytes(b"audio")
        out = self.root / "out"
        out.mkdir()
        (out / "beat_01.jpg").write_bytes(b"frame")
        errors, _ = self.validate(stage="join", make="preview", story="showcase")
        self.assertTrue(any("needs 2 beat images" in error for error in errors), errors)

    def test_optional_theme_history_font_and_chair_can_be_absent(self):
        errors, notices = self.validate(make="preview", story="showcase")
        self.assertEqual(errors, [])
        self.assertTrue(any("theme.txt" in notice for notice in notices), notices)
        self.assertTrue(any("history.txt" in notice for notice in notices), notices)
        self.assertTrue(any("procedural chair" in notice for notice in notices), notices)

    def test_credits_are_required_only_for_full_video(self):
        (self.root / "assets/credits.txt").unlink()
        video_errors, _ = self.validate(make="video")
        preview_errors, _ = self.validate(make="preview", story="showcase")
        self.assertTrue(any("assets/credits.txt" in error for error in video_errors), video_errors)
        self.assertEqual(preview_errors, [])

    def test_texture_archive_must_contain_both_required_images(self):
        with ZipFile(self.root / "assets/Grass004_1K-JPG.zip", "w") as archive:
            archive.writestr("Grass004_1K-JPG_Color.jpg", "color")
        errors, _ = self.validate()
        self.assertTrue(any("Grass004_1K-JPG_NormalGL.jpg" in error for error in errors), errors)


if __name__ == "__main__":
    unittest.main()
