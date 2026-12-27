"""Chooses or writes the story, records the voice, and saves plan.json + voice.wav.

STORY=showcase  the fixed kite story (default)
STORY=daily     Gemini writes a new one from the actions in story.py
"""
import json
import os
import sys
import time
import urllib.request

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

from story import ACTIONS, ITEMS, SHOWCASE

VOICE = "af_heart"     # try "am_michael" for a male voice
FPS = 24
MIN_TOTAL = 62         # seconds: just over one minute
MODELS = ["gemini-flash-lite-latest", "gemini-3.5-flash-lite", "gemini-flash-latest"]
HISTORY = "history.txt"
AFTER_BALLOONS = {"shoot_past", "leaf_blower_steer", "blown_across_town", "pop_balloons"}

PROMPT = """You write a funny vertical video story in second person, as a chain:
"Your X... So you... But... So you..." Each line is one scene, and each scene is shown
by exactly one ACTION from this list (nothing else can be drawn):
{actions}

The item stuck in the tree is one of: {items}.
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
    if item not in ITEMS:
        raise ValueError(f"unknown item {item!r}")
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


def ask_gemini(key):
    history = "; ".join(open(HISTORY).read().split("\n")[-40:]) if os.path.exists(HISTORY) else ""
    theme = open("theme.txt", encoding="utf-8").read().strip() if os.path.exists("theme.txt") else ""
    prompt = PROMPT.format(
        theme=theme or "(none)",
        actions="\n".join(f"- {name}: {what}" for name, (what, _) in ACTIONS.items()),
        items=", ".join(ITEMS), history=history or "(none yet)")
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


def main():
    if os.environ.get("STORY", "showcase") == "daily":
        key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not key:
            sys.exit("The GEMINI_API_KEY secret is missing.")
        story = ask_gemini(key)
        with open(HISTORY, "a") as f:
            f.write(story["title"].replace("\n", " ") + "\n")
    else:
        story = {**SHOWCASE, "wishlist": []}

    tts = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
    speech, rate = [], 24000
    for action, line in story["beats"]:
        samples, rate = tts.create(line, voice=VOICE, speed=1.0, lang="en-us")
        speech.append(samples)
    seconds = [max(ACTIONS[a][1], len(s) / rate + 1.2) for (a, _), s in zip(story["beats"], speech)]
    extra = max(0.0, MIN_TOTAL - sum(seconds)) / len(seconds)

    beats, audio, start = [], [], 0
    for (action, line), samples, length in zip(story["beats"], speech, seconds):
        frames = round((length + extra) * FPS)
        block = np.zeros(frames * rate // FPS, dtype=np.float32)
        lead = int(0.25 * rate)
        piece = samples[: len(block) - lead]
        block[lead:lead + len(piece)] = piece
        audio.append(block)
        beats.append({"action": action, "line": line, "start": start, "frames": frames,
                      "speech": [0.25, round(0.25 + len(piece) / rate, 3)]})
        start += frames

    sf.write("voice.wav", np.concatenate(audio), rate)
    plan = {"title": story["title"], "item": story["item"], "fps": FPS, "total": start,
            "beats": beats, "wishlist": story["wishlist"]}
    with open("plan.json", "w") as f:
        json.dump(plan, f, indent=1)
    print(f"{plan['title']}: {len(beats)} scenes, {start / FPS:.1f} s, {start} frames")


if __name__ == "__main__":
    main()
