"""Validate repository, downloaded, and rendered inputs before workflow work begins."""
import argparse
import json
import math
import os
import re
from pathlib import Path
from zipfile import BadZipFile, ZipFile

CODE_FILES = (
    ".github/workflows/scout-video.yml",
    "prepare_assets.py",
    "scene_assets.py",
    "cartoon_characters.py",
    "reference_cartoon_characters.py",
    "story.py",
    "freeplay.py",
    "choreo.py",
    "free_scene.py",
    "approve.py",
    "actor.py",
    "rig.py",
    "finish.py",
    "workflow_preflight.py",
    "tests/test_workflow_preflight.py",
)

# A glob with one expected match is intentional: silently choosing one of two
# model versions makes the story and renderer disagree about which asset is used.
REQUIRED_ASSETS = (
    ("assets/Grass004_1K-JPG.zip", "assets/Grass004_1K-JPG*.zip", "grass texture archive"),
    ("assets/free_-_skybox_basic_sky.glb", "assets/free_-_skybox_basic_sky*.glb", "skybox"),
    ("assets/tree_animate.glb", "assets/tree_animate*.glb", "tree model"),
    (None, "assets/generic_passenger_car_pack*.glb", "town car pack"),
    ("assets/farm_house.glb", "assets/farm_house*.glb", "house model"),
    ("assets/wooden_fence.glb", "assets/wooden_fence*.glb", "fence model"),
    ("assets/ladder_metallic_tool.glb", "assets/ladder_metallic_tool*.glb", "ladder model"),
)
OPTIONAL_ASSETS = (
    ("assets/chair.glb", "assets/chair*.glb", "chair model", "procedural chair"),
)
FALLBACKS = {"kite", "chair", "leaf_blower", "balloon", "generic_prop"}
VERSION_SUFFIX = re.compile(
    r"(?:[\s_-]*(?:v|ver|version)[\s_-]*\d+|[\s_-]*\(\d+\)|[\s_-]*(?:copy|final|backup)(?:[\s_-]*\d+)?)$",
    re.IGNORECASE,
)


class DuplicateJsonKey(ValueError):
    pass


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJsonKey(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _read_json(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream, object_pairs_hook=_unique_object)


def _matches(root, pattern):
    return sorted(path for path in root.glob(pattern) if path.is_file())


def _canonical_stem(path):
    stem = path.stem
    while True:
        shortened = VERSION_SUFFIX.sub("", stem)
        if shortened == stem:
            return stem.casefold()
        stem = shortened


def _check_single(root, expected, pattern, description, errors, notices, optional=False, fallback=None):
    matches = _matches(root, pattern)
    if len(matches) > 1:
        names = ", ".join(str(path.relative_to(root)) for path in matches)
        errors.append(f"Ambiguous {description}: expected one file matching {pattern}; found {names}.")
        return
    if not matches:
        if optional:
            notices.append(f"Optional {description} missing; using {fallback}.")
        else:
            errors.append(f"Missing required {description}: expected {expected or pattern}.")
        return
    if matches[0].stat().st_size == 0:
        if optional:
            notices.append(f"Optional {description} is empty; using {fallback}.")
        else:
            errors.append(f"Required {description} is empty: {matches[0].relative_to(root)}.")
        return
    if expected and matches[0].relative_to(root).as_posix() != expected:
        if optional:
            notices.append(
                f"{description} at {matches[0].relative_to(root)} is not the configured {expected}; "
                f"using {fallback}."
            )
        else:
            errors.append(
                f"Missing required {description}: expected {expected}; found alternative "
                f"{matches[0].relative_to(root)}. Rename it or update the renderer configuration."
            )


def _check_catalog(root, errors, notices):
    path = root / "assets/catalog.json"
    if not path.is_file():
        errors.append("Missing required file: assets/catalog.json.")
        return
    try:
        catalog = _read_json(path)
    except (OSError, json.JSONDecodeError, DuplicateJsonKey) as error:
        errors.append(f"Invalid assets/catalog.json: {error}.")
        return
    if not isinstance(catalog, dict) or not isinstance(catalog.get("story_items"), dict):
        errors.append("Invalid assets/catalog.json: expected an object with a story_items object.")
        return

    entries = catalog["story_items"]
    references = {}
    display_names = {}
    models = [
        path for path in (root / "assets").iterdir()
        if path.is_file() and path.suffix.lower() == ".glb"
    ]
    for item_id, entry in entries.items():
        if not isinstance(item_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", item_id):
            errors.append(f"Invalid story item ID in assets/catalog.json: {item_id!r}.")
            continue
        if not isinstance(entry, dict):
            errors.append(f"Catalog entry {item_id!r} must be an object.")
            continue
        name = entry.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"Catalog entry {item_id!r} needs a non-empty name.")
        elif name.strip().casefold() in display_names:
            errors.append(
                f"Duplicate story item name {name.strip()!r}: used by "
                f"{display_names[name.strip().casefold()]!r} and {item_id!r}."
            )
        else:
            display_names[name.strip().casefold()] = item_id
        filename = entry.get("file")
        if filename is not None:
            if (
                not isinstance(filename, str)
                or Path(filename).name != filename
                or not filename.lower().endswith(".glb")
            ):
                errors.append(f"Catalog entry {item_id!r} file must be a .glb filename inside assets/.")
                continue
            key = filename.casefold()
            if key in references:
                errors.append(
                    f"Duplicate catalog model reference {filename!r}: used by "
                    f"{references[key]!r} and {item_id!r}."
                )
            else:
                references[key] = item_id
            selected = root / "assets" / filename
            alternatives = [
                model for model in models
                if _canonical_stem(model) == _canonical_stem(Path(filename))
            ]
            if len(alternatives) > 1:
                names = ", ".join(str(model.relative_to(root)) for model in alternatives)
                errors.append(
                    f"Ambiguous versions for catalog item {item_id!r}: {names}. "
                    "Keep one version or select a single file in the catalog."
                )
            elif not selected.is_file() or selected.stat().st_size == 0:
                if alternatives:
                    names = ", ".join(str(model.relative_to(root)) for model in alternatives)
                    notices.append(
                        f"Catalog file assets/{filename} is missing; using {entry.get('fallback')} "
                        f"fallback. Similar file(s) {names} are not selected automatically."
                    )
                else:
                    notices.append(
                        f"Catalog file assets/{filename} is missing; using {entry.get('fallback')} fallback."
                    )

        fallback = entry.get("fallback")
        if not isinstance(fallback, str) or fallback not in FALLBACKS:
            errors.append(
                f"Catalog entry {item_id!r} needs a supported fallback: {', '.join(sorted(FALLBACKS))}."
            )
        height = entry.get("height", 1.8)
        if (
            isinstance(height, bool)
            or not isinstance(height, (int, float))
            or not math.isfinite(height)
            or not 0.05 <= height <= 20
        ):
            errors.append(f"Catalog entry {item_id!r} height must be between 0.05 and 20 metres.")
        rotation = entry.get("rotation_degrees", [0, 0, 0])
        if (
            not isinstance(rotation, list)
            or len(rotation) != 3
            or any(isinstance(value, bool) or not isinstance(value, (int, float))
                   or not math.isfinite(value) for value in rotation)
        ):
            errors.append(f"Catalog entry {item_id!r} rotation_degrees must contain three numbers.")
        if not isinstance(entry.get("tether", False), bool):
            errors.append(f"Catalog entry {item_id!r} tether must be true or false.")
    if not entries:
        errors.append("assets/catalog.json has no story_items.")


def _check_texture_archive(root, errors):
    path = root / "assets/Grass004_1K-JPG.zip"
    if not path.is_file():
        return
    required = {"Grass004_1K-JPG_Color.jpg", "Grass004_1K-JPG_NormalGL.jpg"}
    try:
        with ZipFile(path) as archive:
            missing = sorted(required.difference(archive.namelist()))
    except (OSError, BadZipFile) as error:
        errors.append(f"Invalid required texture archive assets/Grass004_1K-JPG.zip: {error}.")
        return
    if missing:
        errors.append(
            "Texture archive assets/Grass004_1K-JPG.zip is missing: " + ", ".join(missing) + "."
        )


def _check_plan_and_voice(root, errors):
    plan_path, voice_path = root / "plan.json", root / "voice.wav"
    for path in (plan_path, voice_path):
        if not path.is_file() or path.stat().st_size == 0:
            errors.append(f"Missing or empty generated input: {path.relative_to(root)}.")
    if not plan_path.is_file():
        return None
    try:
        plan = _read_json(plan_path)
    except (OSError, json.JSONDecodeError, DuplicateJsonKey) as error:
        errors.append(f"Invalid plan.json: {error}.")
        return None
    if not isinstance(plan, dict):
        errors.append("Invalid plan.json: expected a JSON object.")
        return None
    total, fps, beats = plan.get("total"), plan.get("fps"), plan.get("beats")
    if isinstance(total, bool) or not isinstance(total, int) or total <= 0:
        errors.append("Invalid plan.json: total must be a positive frame count.")
    if isinstance(fps, bool) or not isinstance(fps, int) or fps <= 0:
        errors.append("Invalid plan.json: fps must be a positive integer.")
    if not isinstance(beats, list) or not beats:
        errors.append("Invalid plan.json: beats must be a non-empty array.")
    return plan


def validate(root, stage, make, story, env=None):
    root = Path(root)
    env = env or {}
    errors, notices = [], []
    if stage not in {"plan", "runtime", "source", "render", "join"}:
        return [f"Unknown preflight stage {stage!r}."], notices
    if make not in {"preview", "video"}:
        errors.append(f"MAKE must be preview or video, got {make!r}.")
    if story not in {"showcase", "daily", "free", "approved"}:
        errors.append(f"STORY must be showcase, daily, free or approved, got {story!r}.")

    for filename in CODE_FILES:
        if not (root / filename).is_file():
            errors.append(f"Missing required workflow file: {filename}.")
    _check_catalog(root, errors, notices)
    for expected, pattern, description in REQUIRED_ASSETS:
        _check_single(root, expected, pattern, description, errors, notices)
    _check_texture_archive(root, errors)
    for expected, pattern, description, fallback in OPTIONAL_ASSETS:
        _check_single(root, expected, pattern, description, errors, notices, optional=True, fallback=fallback)

    if make == "video":
        credits = root / "assets/credits.txt"
        if not credits.is_file() or not credits.read_text(encoding="utf-8").strip():
            errors.append("Full video requires a non-empty assets/credits.txt.")
    else:
        notices.append("Preview does not read assets/credits.txt.")
    if not (root / "theme.txt").is_file():
        notices.append("Optional theme.txt missing; the story will use no scout theme.")
    if not (root / "history.txt").is_file():
        notices.append("Optional history.txt missing; no earlier stories will be excluded.")
    font = root / "fonts/Anton-Regular.ttf"
    if not font.is_file() or font.stat().st_size == 0:
        notices.append("Optional fonts/Anton-Regular.ttf missing; ffmpeg will use a fallback font.")

    if stage in {"plan", "runtime"} and story in {"daily", "free"} and not env.get("GEMINI_API_KEY", "").strip():
        errors.append(f"STORY={story} requires the GEMINI_API_KEY secret.")
    if stage in {"plan", "join"}:
        if not env.get("TOKEN", "").strip():
            errors.append("Telegram output requires the TELEGRAM_BOT_TOKEN secret.")
        if not env.get("CHAT", "").strip():
            errors.append("Telegram output requires the TELEGRAM_CHAT_ID secret.")

    if stage == "runtime" and story != "approved":
        for filename in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
            path = root / filename
            if not path.is_file() or path.stat().st_size == 0:
                errors.append(f"Missing or empty downloaded voice model: {filename}.")

    if stage in {"render", "join"}:
        plan = _check_plan_and_voice(root, errors)
    else:
        plan = None

    if stage == "join" and isinstance(plan, dict):
        out = root / "out"
        if make == "preview":
            frames = sorted(out.glob("beat_*.jpg")) if out.is_dir() else []
            expected_count = len(plan.get("beats", [])) if isinstance(plan.get("beats"), list) else 0
            if len(frames) != expected_count:
                errors.append(
                    f"Preview needs {expected_count} beat images in out/; found {len(frames)}."
                )
            empty = [str(frame.relative_to(root)) for frame in frames if frame.stat().st_size == 0]
            if empty:
                errors.append("Preview has empty frame image(s): " + ", ".join(empty[:5]) + ".")
        elif make == "video" and isinstance(plan.get("total"), int):
            missing = [
                f"out/{frame:05d}.jpg" for frame in range(plan["total"])
                if not (out / f"{frame:05d}.jpg").is_file()
                or (out / f"{frame:05d}.jpg").stat().st_size == 0
            ]
            if missing:
                sample = ", ".join(missing[:5])
                suffix = " ..." if len(missing) > 5 else ""
                errors.append(f"Video is missing {len(missing)} rendered frame(s): {sample}{suffix}.")
    return errors, notices


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plan", "runtime", "source", "render", "join"))
    args = parser.parse_args()
    errors, notices = validate(
        Path.cwd(),
        args.stage,
        os.environ.get("MAKE", "video"),
        os.environ.get("STORY", "daily"),
        os.environ,
    )
    for notice in notices:
        print(f"NOTICE: {notice}")
    if errors:
        print("PREFLIGHT FAILED:")
        for error in errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)
    print(f"Preflight passed ({args.stage}).")


if __name__ == "__main__":
    main()
