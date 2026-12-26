"""Writes a new story (Gemini) and its voiceover (Kokoro)."""
import json, math, os, random, re, sys, urllib.request
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

VOICE = "af_heart"   # try "am_michael" for a male voice
FPS = 24
MODELS = ["gemini-flash-lite-latest", "gemini-3.5-flash-lite", "gemini-flash-latest"]
THEMES = ["a kite stuck in a tree", "fruit on a very tall tree", "better phone signal",
          "a hat blown away", "a football on the neighbour's roof", "avoiding chores",
          "seeing the whole city", "a runaway paper plane"]
SAMPLE = {"title": "One balloon is not enough",
          "lines": ["You want to reach your roof.", "But one balloon can't lift you.",
                    "So you tie on dozens.", "Now you can't get down."],
          "shirt": "#ffd22b", "sky": "#88c2f9"}
PROMPT = """Write a funny, original 4-line story in second person ("you") for a short video.
The animation is fixed: a man stands in his backyard beside his house.
Line 1: he wants something that is up high.
Line 2: he has one balloon, which cannot lift him.
Line 3: dozens of balloons appear and tie onto him.
Line 4: he floats away into the sky, with a funny consequence.
Each line: simple English, at most 9 words, no emojis.
Reply with JSON only: {"title": "...", "lines": ["...","...","...","..."],
"shirt": "#rrggbb", "sky": "#rrggbb"}
Theme: """


def check(story):
    lines = [" ".join(str(x).split()) for x in story["lines"]]
    if len(lines) != 4 or not all(0 < len(x) <= 60 for x in lines):
        raise ValueError("story needs 4 short lines")
    for k in ("shirt", "sky"):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(story.get(k, ""))):
            story[k] = SAMPLE[k]
    story["lines"] = lines
    story["title"] = str(story.get("title", "New video"))[:80]
    return story


def ask_gemini(key):
    body = {"contents": [{"parts": [{"text": PROMPT + random.choice(THEMES)}]}],
            "generationConfig": {"responseMimeType": "application/json"}}
    for model in MODELS:
        req = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "x-goog-api-key": key})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                reply = json.load(r)
            parts = reply["candidates"][0]["content"]["parts"]
            return check(json.loads("".join(p.get("text", "") for p in parts)))
        except Exception as e:
            print(f"{model} failed: {e}")
    sys.exit("All Gemini models failed. Check the GEMINI_API_KEY secret.")


key = os.environ.get("GEMINI_API_KEY", "").strip()
if key:
    story = ask_gemini(key)
elif os.environ.get("GITHUB_EVENT_NAME") == "schedule":
    sys.exit("Add the GEMINI_API_KEY secret to use the daily schedule.")
else:
    print("No GEMINI_API_KEY yet: using the sample story.")
    story = dict(SAMPLE)

tts = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
audio_parts, story["frames"] = [], []
for line in story["lines"]:
    speech, rate = tts.create(line, voice=VOICE, speed=1.0, lang="en-us")
    frames = max(60, math.ceil((len(speech) / rate + 0.5) * FPS))  # at least 2.5 s
    block = np.zeros(frames * rate // FPS, dtype=np.float32)
    start = int(0.15 * rate)
    block[start:start + len(speech)] = speech
    audio_parts.append(block)
    story["frames"].append(frames)

sf.write("voice.wav", np.concatenate(audio_parts), rate)
with open("script.json", "w") as f:
    json.dump(story, f, indent=2)
with open("caption.txt", "w") as f:
    f.write(story["title"] + "\nWatch it, then decide whether to post it.")
print(json.dumps(story, indent=2))
