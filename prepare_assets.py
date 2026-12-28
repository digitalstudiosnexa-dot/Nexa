"""Chooses or writes an asset-aware story, then saves plan.json + voice.wav.

STORY=showcase  the fixed kite story (default)
STORY=daily     Gemini writes a new one from the actions in story.py
"""
import json
import math
import os
import re
import sys
import time
import urllib.request

import numpy as np
import soundfile as sf

import freeplay
from story import ACTIONS, SHOWCASE

VOICE = "af_heart"     # try "am_michael" for a male voice
FPS = 24
MODELS = ["gemini-flash-lite-latest", "gemini-3.5-flash-lite", "gemini-flash-latest"]
HISTORY = "history.txt"
CATALOG = "assets/catalog.json"
AFTER_BALLOONS = {"shoot_past", "leaf_blower_steer", "blown_across_town", "pop_balloons"}
FALLBACKS = {"kite", "chair", "leaf_blower", "balloon", "generic_prop"}

PROMPT = """You write a funny vertical video story in second person, as a chain:
"Your X... So you... But... So you..." Each line is one scene, and each scene is shown
by exactly one ACTION from this list (nothing else can be drawn):
{actions}

The item stuck in the tree must be one of these available, renderable choices:
{items}
For a missing GLB, the renderer uses the listed simplified code-generated fallback.
Rules:
- 13 to 16 scenes. The first action is stuck_in_tree. The last action is both_stuck.
- Each line: simple English, at most 10 words, no emojis, no brand names, no real people.
- Never describe anything the action does not show.
- tie_one_balloon comes before balloon_too_weak. tie_many_balloons comes before
  shoot_past, leaf_blower_steer, blown_across_town and pop_balloons.
- ladder_on_chair comes before chair_tips.
- Family friendly. Surprise the viewer.
Do not repeat these earlier stories: {history}
If the actions can show it, lean the wording toward this trend: {theme}
"wishlist": up to 3 objects (one or two words each) that are NOT available and that would
make better stories next time.
Reply with JSON only:
{{"title": "...", "item": "kite", "beats": [{{"action": "...", "line": "..."}}], "wishlist": ["..."]}}"""


def check(story):
    """Raise ValueError if the story cannot be drawn."""
    item = story.get("item")
    if item not in available_items():
        raise ValueError(f"item {item!r} is not available to the renderer")
    beats = [(b["action"], " ".join(str(b["line"]).split())) for b in story["beats"]]
    if not 12 <= len(beats) <= 18:
        raise ValueError(f"{len(beats)} scenes")
    seen = set()
    for action, line in beats:
        if action not in ACTIONS:
            raise ValueError(f"unknown action {action!r}")
        if not 0 < len(line) <= 70:
            raise ValueError(f"bad line {line!r}")
        if action in AFTER_BALLOONS and "tie_many_balloons" not in seen:
            raise ValueError(f"{action} before tie_many_balloons")
        if action == "balloon_too_weak" and "tie_one_balloon" not in seen:
            raise ValueError("balloon_too_weak before tie_one_balloon")
        if action == "chair_tips" and "ladder_on_chair" not in seen:
            raise ValueError("chair_tips before ladder_on_chair")
        seen.add(action)
    if beats[0][0] != "stuck_in_tree" or beats[-1][0] != "both_stuck":
        raise ValueError("must start with stuck_in_tree and end with both_stuck")
    wishlist = [" ".join(str(w).split())[:40] for w in story.get("wishlist", []) if str(w).strip()]
    return {"title": str(story.get("title") or "New story")[:80], "item": item,
            "beats": beats, "wishlist": wishlist[:3]}


def available_items():
    with open(CATALOG, encoding="utf-8") as f:
        catalog = json.load(f)
    if not isinstance(catalog, dict):
        raise ValueError(f"{CATALOG} must contain a JSON object")
    entries = catalog.get("story_items")
    if not isinstance(entries, dict):
        raise ValueError(f"{CATALOG} must contain a story_items object")

    available = {}
    for item_id, entry in entries.items():
        if not isinstance(item_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", item_id):
            raise ValueError(f"Invalid story item ID: {item_id!r}")
        if not isinstance(entry, dict):
            raise ValueError(f"Story item {item_id!r} must be an object")
        name = entry.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Story item {item_id!r} needs a display name")

        filename = entry.get("file")
        if filename is not None and (
            not isinstance(filename, str)
            or os.path.basename(filename) != filename
            or not filename.lower().endswith(".glb")
        ):
            raise ValueError(f"Story item {item_id!r} needs a GLB filename inside assets/")
        fallback = entry.get("fallback")
        if not isinstance(fallback, str) or fallback not in FALLBACKS:
            raise ValueError(f"Story item {item_id!r} needs a supported code fallback")
        file_path = os.path.join("assets", filename) if filename is not None else None
        has_file = file_path is not None and os.path.isfile(file_path) and os.path.getsize(file_path) > 0
        if filename is not None and not has_file:
            print(f"GLB assets/{filename} missing or empty; using {fallback} code fallback")

        height = float(entry.get("height", 1.8))
        rotation = entry.get("rotation_degrees", [0, 0, 0])
        if not math.isfinite(height) or not 0.05 <= height <= 20:
            raise ValueError(f"Story item {item_id!r} has an invalid height")
        if (
            not isinstance(rotation, list)
            or len(rotation) != 3
            or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in rotation)
        ):
            raise ValueError(f"Story item {item_id!r} needs three rotation_degrees values")
        tether = entry.get("tether", False)
        if not isinstance(tether, bool):
            raise ValueError(f"Story item {item_id!r} tether must be true or false")

        available[item_id] = {
            "name": name.strip(),
            "file": filename if has_file else None,
            "fallback": fallback,
            "height": height,
            "rotation_degrees": rotation,
            "tether": tether,
        }
    return available


def beat_frames(action, speech, sample_rate):
    duration = max(ACTIONS[action][1], len(speech) / sample_rate + 1.2)
    return round(duration * FPS)


def ask_gemini(key):
    history = "; ".join(open(HISTORY).read().split("\n")[-40:]) if os.path.exists(HISTORY) else ""
    theme = open("theme.txt", encoding="utf-8").read().strip() if os.path.exists("theme.txt") else ""
    items = available_items()
    if not items:
        sys.exit(f"No story items are configured in {CATALOG}.")
    prompt = PROMPT.format(
        theme=theme or "(none)",
        actions="\n".join(f"- {name}: {what}" for name, (what, _) in ACTIONS.items()),
        items="\n".join(
            f"- {item_id}: {item['name']} "
            f"({'assets/' + item['file'] if item['file'] else item['fallback'] + ' procedural fallback'})"
            for item_id, item in items.items()),
        history=history or "(none yet)")
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 1.1}}
    for attempt in range(2):
        for model in MODELS:
            request = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json", "x-goog-api-key": key})
            try:
                with urllib.request.urlopen(request, timeout=90) as reply:
                    parts = json.load(reply)["candidates"][0]["content"]["parts"]
                return check(json.loads("".join(p.get("text", "") for p in parts)))
            except Exception as error:
                print(f"{model} failed: {error}")
        time.sleep(30)
    sys.exit("Gemini could not write a usable story. Check the GEMINI_API_KEY secret.")


def speak(lines, shortest):
    """Voice every line; returns beat timings and the sound track."""
    from kokoro_onnx import Kokoro
    tts = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
    clips = []
    for line in lines:
        samples, rate = tts.create(line, voice=VOICE, speed=1.0, lang="en-us")
        clips.append(samples)
    return lay_out(lines, clips, rate, shortest)


def lay_out(lines, clips, rate, shortest):
    """Give every line its scene length and write voice.wav."""
    beats, audio, start = [], [], 0
    for line, seconds, samples in zip(lines, shortest, clips):
        frames = round(max(seconds, len(samples) / rate + 1.2) * FPS)
        block = np.zeros(frames * rate // FPS, dtype=np.float32)
        lead = int(0.25 * rate)
        piece = samples[: len(block) - lead]
        block[lead:lead + len(piece)] = piece
        audio.append(block)
        beats.append({"line": line, "start": start, "frames": frames,
                      "speech": [0.25, round(0.25 + len(piece) / rate, 3)]})
        start += frames
    sf.write("voice.wav", np.concatenate(audio), rate)
    return beats, start


def make_free():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        sys.exit("The GEMINI_API_KEY secret is missing.")
    items = freeplay.load_items()
    story = freeplay.write_story(key, items)
    beats, total = speak([b[2] for b in story["beats"]], [freeplay.MOVES[b[0]][1] for b in story["beats"]])
    for beat, (move, item_id, _) in zip(beats, story["beats"]):
        beat.update(action=move, item=item_id)
    credits, unknown = freeplay.credit_lines(story["sizes"], items)
    plan = {
        "mode": "free", "title": story["title"], "place": story["place"], "mood": story["mood"],
        "items": {i: {"file": items[i]["file"], "fallback": items[i]["fallback"], "size": size,
                      "rotation": items[i]["rotation"]} for i, size in story["sizes"].items()},
        "fps": FPS, "total": total, "beats": beats, "wishlist": story["wishlist"],
        "credits": credits, "uncredited": unknown,
    }
    with open("plan.json", "w") as f:
        json.dump(plan, f, indent=1)
    with open(HISTORY, "a") as f:
        f.write(freeplay.history_line(story) + "\n")
    print(f"{plan['title']}: {len(beats)} scenes, {total / FPS:.1f} s, {story['place']}, {story['mood']}")


def make_approved(folder="approved"):
    """The story and voice that were reviewed on Telegram, unchanged."""
    path = os.path.join(folder, "story.json")
    if not os.path.exists(path):
        sys.exit("No saved story. Run the workflow with make=story first.")
    with open(path, encoding="utf-8") as f:
        plan = json.load(f)
    if not plan.get("total"):
        sys.exit("The saved story has no voice. Run make=story again.")
    audio, rate = sf.read(os.path.join(folder, "voice.flac"), dtype="int16")
    sf.write("voice.wav", audio, rate)
    if os.path.isfile("assets/new_man.glb"):
        info = freeplay.glb_info("assets/new_man.glb")
        if info.get("author"):
            plan["credits"].append(f'"{info.get("title", "Character")}" by {info["author"]}, '
                                   f'{info.get("license", "")}: {info.get("source", "")}')
        else:
            plan["uncredited"].append("new_man.glb")
    with open("plan.json", "w") as f:
        json.dump(plan, f, indent=1)
    if os.environ.get("MAKE") == "video":
        with open(HISTORY, "a") as f:
            f.write(plan["history"] + "\n")
    print(f"Approved story: {plan['title']}, {plan['total'] / FPS:.1f} s")


def main():
    if os.environ.get("STORY") == "approved":
        return make_approved()
    if os.environ.get("STORY") == "free":
        return make_free()
    if os.environ.get("STORY", "showcase") == "daily":
        key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not key:
            sys.exit("The GEMINI_API_KEY secret is missing.")
        story = ask_gemini(key)
        with open(HISTORY, "a") as f:
            f.write(story["title"].replace("\n", " ") + "\n")
    else:
        story = {**SHOWCASE, "wishlist": []}
    items = available_items()
    if story["item"] not in items:
        sys.exit(f"Story item {story['item']!r} is not configured in {CATALOG}.")
    item = items[story["item"]]

    from kokoro_onnx import Kokoro
    tts = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
    speech, rate = [], 24000
    for action, line in story["beats"]:
        samples, rate = tts.create(line, voice=VOICE, speed=1.0, lang="en-us")
        speech.append(samples)

    beats, audio, start = [], [], 0
    for (action, line), samples in zip(story["beats"], speech):
        frames = beat_frames(action, samples, rate)
        block = np.zeros(frames * rate // FPS, dtype=np.float32)
        lead = int(0.25 * rate)
        piece = samples[: len(block) - lead]
        block[lead:lead + len(piece)] = piece
        audio.append(block)
        beats.append({"action": action, "line": line, "start": start, "frames": frames,
                      "speech": [0.25, round(0.25 + len(piece) / rate, 3)]})
        start += frames

    sf.write("voice.wav", np.concatenate(audio), rate)
    plan = {
        "title": story["title"],
        "item": story["item"],
        "item_file": item["file"],
        "item_fallback": item["fallback"],
        "item_height": item["height"],
        "item_rotation_degrees": item["rotation_degrees"],
        "item_tether": item["tether"],
        "fps": FPS,
        "total": start,
        "beats": beats,
        "wishlist": story["wishlist"],
    }
    with open("plan.json", "w") as f:
        json.dump(plan, f, indent=1)
    print(f"{plan['title']}: {len(beats)} scenes, {start / FPS:.1f} s, {start} frames")


if __name__ == "__main__":
    main()
