"""Gemini writes a skit from SKILL.md and voices it in Amharic. Saves plan.json + voice.wav.

PREVIEW=true writes the skit but makes no voice (stills only).
"""
import base64
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request
import wave

import numpy as np

from cartoon_assets import ACTIONS, CHARACTERS, EFFECTS, PLACES, PROPS, VEHICLES
from cartoon_story import OUTDOOR, PEOPLE_ACTIONS, PLANT_ACTIONS, SETTINGS, check

FPS = 24
RATE = 24000
STORY_MODELS = ["gemini-flash-latest", "gemini-flash-lite-latest", "gemini-3.5-flash-lite"]
TTS_MODELS = ["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
SKILL = "SKILL.md"
HISTORY = "cartoon_history.txt"
VOICES = {   # Gemini voice, how to say it
    "man": ("Charon", "like a cheerful man"),
    "woman": ("Kore", "like a practical woman"),
    "plant": ("Puck", "like a small, grumpy, deadpan character"),
}

# added by code after SKILL.md, so editing SKILL.md cannot break the renderer
CONTRACT = """
## Fixed rules of the animation
Only these things can be drawn. Do not mention anything else happening on screen.
- setting, one of:
{settings}
- speakers: man, woman, plant, and at most ONE guest if it helps the story
- guests (actions: talk, jump, shocked): {guests}
- actions for the man and woman: {people}
- actions for the plant: {plant}
- A man or woman line may add "prop", one thing they hold up,
  only with these actions: talk, proud, point, laugh, shocked, shrug, sad. Props: {props}
- Any line may add "effect": {effects}
- In an outdoor setting ({outdoor}) a line may add "vehicle", which drives past: {vehicles}
- 3 to 6 lines. A person speaks first. The plant says the last line.
- Every line and the title are in Ethiopic script, with no Latin letters.
Earlier skits, do something different: {history}
{problem}
Reply with JSON only:
{{"title": "...", "setting": "park",
"beats": [{{"speaker": "man", "action": "talk", "line": "..."}}]}}"""


def read(path):
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


def build_prompt(problem=""):
    skill = read(SKILL)
    if not skill:
        sys.exit(f"{SKILL} is missing or empty.")
    def listing(assets, note=lambda a: ""):
        return "; ".join(f"{n} ({a.DESCRIPTION}{note(a)})" for n, a in assets.items()) or "(none)"

    return skill + "\n" + CONTRACT.format(
        guests=listing(CHARACTERS), vehicles=listing(VEHICLES), outdoor=", ".join(OUTDOOR),
        effects=listing(EFFECTS, lambda a: ", outdoors only" if getattr(a, "OUTDOOR_ONLY", False) else ""),
        settings="\n".join(f"  {name}: {PLACES[name].DESCRIPTION}" for name in SETTINGS),
        people=", ".join(f"{a} ({ACTIONS[a].DESCRIPTION})" if a in ACTIONS else a for a in PEOPLE_ACTIONS),
        props="; ".join(f"{name} ({asset.DESCRIPTION})" for name, asset in PROPS.items()) or "(none)",
        plant="; ".join(f"{k} ({v})" for k, v in PLANT_ACTIONS.items()),
        history="; ".join(read(HISTORY).split("\n")[-40:]) or "(none yet)",
        problem=f"Your last answer was rejected: {problem}. Fix that." if problem else "")


def gemini(key, model, body):
    request = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(request, timeout=180) as reply:
        return json.load(reply)["candidates"][0]["content"]["parts"]


def write_story(key, ask=gemini, wait=30):
    problem = ""
    for _ in range(3):
        for model in STORY_MODELS:
            body = {"contents": [{"parts": [{"text": build_prompt(problem)}]}],
                    "generationConfig": {"responseMimeType": "application/json", "temperature": 1.1}}
            try:
                return check(json.loads("".join(p.get("text", "") for p in ask(key, model, body))))
            except Exception as error:
                problem = str(error)[:300]
                print(f"{model} failed: {problem}")
        time.sleep(wait)
    sys.exit("Gemini could not write a usable skit. See the messages above.")


def say(key, speaker, line, ask=gemini):
    """One Amharic line as samples from -1 to 1. Waits and retries at the free limit."""
    voice, manner = VOICES[speaker] if speaker in VOICES else CHARACTERS[speaker].VOICE
    body = {"contents": [{"parts": [{"text": f"Say in Amharic, {manner}: {line}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    problem = ""
    for _ in range(6):
        for model in TTS_MODELS:
            try:
                part = ask(key, model, body)[0]["inlineData"]
                rate = re.search(r"rate=(\d+)", part.get("mimeType", ""))
                if rate and int(rate[1]) != RATE:
                    raise ValueError(f"unexpected sample rate {rate[1]}")
                samples = np.frombuffer(base64.b64decode(part["data"]), dtype="<i2")
                loud = np.flatnonzero(np.abs(samples.astype(np.int32)) > 400)
                if not len(loud):
                    raise ValueError("the voice clip is silent")
                pad = RATE // 20
                return samples[max(0, loud[0] - pad):loud[-1] + pad].astype(np.float32) / 32768
            except urllib.error.HTTPError as error:
                problem = f"{model}: HTTP {error.code} {error.read().decode()[:700]}"
            except Exception as error:
                problem = f"{model}: {error!r}"
            print(problem)
        delay = re.search(r'retryDelay"?\s*:\s*"(\d+)', problem)
        time.sleep(min(90, int(delay[1]) + 2 if delay else 30))
    sys.exit("Gemini would not voice a line (free limit reached?). " + problem[:300])


def mouth(samples, frames, lead):
    """How far the mouth is open (0..1) in each frame, taken from the voice."""
    step = RATE / FPS
    levels = []
    for n in range(frames):
        a = int(n * step - lead)
        piece = samples[max(a, 0):max(a + int(step), 0)]
        levels.append(float(np.sqrt(np.mean(piece ** 2))) if len(piece) else 0.0)
    top = max(levels) or 1.0
    return [round(min(1.0, v / top * 1.4), 2) for v in levels]


def make_plan(story, speak):
    """speak(speaker, line) returns the audio samples for one line."""
    beats, audio, start = [], [], 0
    for i, beat in enumerate(story["beats"]):
        samples = speak(beat["speaker"], beat["line"])
        lead = int((1.1 if beat["action"] == "leave" else 0.25) * RATE)
        tail = 3.2 if i == len(story["beats"]) - 1 else 0.45
        frames = math.ceil(((lead + len(samples)) / RATE + tail) * FPS)
        block = np.zeros(frames * RATE // FPS, dtype=np.float32)
        block[lead:lead + len(samples)] = samples[:len(block) - lead]
        audio.append(block)
        beats.append({**beat, "start": start, "frames": frames,
                      "speech": [lead / RATE, round((lead + len(samples)) / RATE, 3)],
                      "mouth": mouth(samples, frames, lead)})
        start += frames
    return {**story, "beats": beats, "fps": FPS, "total": start}, np.concatenate(audio)


def quiet(speaker, line):
    """Stand-in timing for stills: no voice is made."""
    return np.zeros(int(RATE * 0.55 * len(line.split())), dtype=np.float32)


def save(plan, audio):
    with open("plan.json", "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    with wave.open("voice.wav", "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes())


def main():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        sys.exit("The GEMINI_API_KEY secret is missing.")
    story = write_story(key)
    preview = os.environ.get("PREVIEW") == "true"
    plan, audio = make_plan(story, quiet if preview else lambda s, line: say(key, s, line))
    save(plan, audio)
    print(f"{plan['title']}: {len(plan['beats'])} lines, {plan['total'] / FPS:.1f} s")


if __name__ == "__main__":
    main()
