"""Step one of an approved video: scout a niche, write it in Amharic, send it for review.

Saves approved/story.json and approved/voice.flac. Nothing is animated here; the video run
with STORY=approved later uses exactly these files.
"""
import base64
import datetime
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

import numpy as np
import soundfile as sf

import freeplay
import trend
from finish import telegram
from prepare_assets import FPS, lay_out

VOICE = "Charon"                 # the male voice chosen from the test clips
TTS_MODELS = ["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
STORY_MODELS = ["gemini-flash-latest", "gemini-flash-lite-latest", "gemini-3.5-flash-lite"]
RATE = 24000


def scout(key, owned):
    """One trending idea; says whether a live web search was really used."""
    values = {"actions": "; ".join(m[0] for m in freeplay.MOVES.values()), "owned": ", ".join(owned),
              "places": "; ".join(freeplay.PLACES.values()), "past": "(none)"}
    ideas, searched = trend.ask(key, trend.PROMPT.format(
        research="First search the web for short-video story niches going viral this week, "
                 "including what Ethiopian and Amharic-speaking viewers watch. "
                 "Use mainly the owned models.", **values), True)
    source = "live web search"
    if not ideas or not searched:
        words = trending()
        second, _ = trend.ask(key, trend.PROMPT.format(
            research=f"Searches trending today (use only if suitable): {words or 'not available'}", **values), False)
        ideas = second or ideas
        source = ("today's Google trending searches; full web search was not available" if words
                  else "no live data, so this is a guess")
    if not ideas:
        sys.exit("The scout got no idea from Gemini. See the messages above.")
    return ideas[0], source


def trending():
    """Trending searches in Ethiopia and the US, from Google Trends."""
    words = []
    for place in ("ET", "US"):
        try:
            request = urllib.request.Request(trend.TRENDS.replace("geo=US", "geo=" + place),
                                             headers={"User-Agent": "Mozilla/5.0"})
            words += re.findall(r"<title>([^<]+)</title>", trend.fetch(request))[1:13]
        except Exception as error:
            print(f"Trend list {place} failed: {error}")
    return ", ".join(words)


def trim(samples):
    """Cut the silence before and after a spoken line."""
    loud = np.flatnonzero(np.abs(samples.astype(np.int32)) > 400)
    if not len(loud):
        raise ValueError("the voice clip is silent")
    pad = RATE // 20
    return samples[max(0, loud[0] - pad): loud[-1] + pad]


def say(key, line, models):
    """One line as 16-bit samples. Waits and retries when the free limit says to."""
    problem = ""
    for attempt in range(6):
        for model in models:
            body = {"contents": [{"parts": [{"text": "Say in Amharic, as a lively storyteller: " + line}]}],
                    "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                        "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
            request = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json", "x-goog-api-key": key})
            try:
                with urllib.request.urlopen(request, timeout=180) as reply:
                    part = json.load(reply)["candidates"][0]["content"]["parts"][0]["inlineData"]
                rate = re.search(r"rate=(\d+)", part.get("mimeType", ""))
                if rate and int(rate[1]) != RATE:
                    raise ValueError(f"unexpected sample rate {rate[1]}")
                return trim(np.frombuffer(base64.b64decode(part["data"]), dtype="<i2"))
            except urllib.error.HTTPError as error:
                problem = f"{model}: HTTP {error.code} {error.read().decode()[:700]}"
            except Exception as error:
                problem = f"{model}: {error!r}"
            print(problem)
        wait = re.search(r'retryDelay"?\s*:\s*"(\d+)', problem)
        time.sleep(min(90, int(wait[1]) + 2 if wait else 30))
    raise RuntimeError("Gemini would not voice a line (free limit reached?). " + problem[:300])


def review_text(idea, source, story):
    lines = [f"STORY FOR REVIEW: {story['title']}", f"Niche: {idea['niche']} ({source})", f"Why: {idea['why']}",
             f"Place: {story['place']}, {story['mood']}. Objects: {', '.join(story['sizes'])}", ""]
    for n, ((_, _, line), english) in enumerate(zip(story["beats"], story["english"]), 1):
        lines += [f"{n}. {line}", f"    ({english})"]
    lines += ["", "Nothing is animated yet. Reply to Claude: proceed, or say what to change."]
    return "\n".join(lines)


def save(plan):
    with open("approved/story.json", "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)


def main():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        sys.exit("The GEMINI_API_KEY secret is missing.")
    items = freeplay.load_items()
    idea, source = scout(key, [item["name"] for item in items.values()])
    story = freeplay.write_story(key, items, language="am", models=STORY_MODELS, rounds=6, wait=45,
                                 idea=trend.saved(idea, datetime.date.today(), [i["name"] for i in items.values()]))
    credits, unknown = freeplay.credit_lines(story["sizes"], items)
    plan = {
        "mode": "free", "language": "am", "quality": "high", "title": story["title"],
        "place": story["place"], "mood": story["mood"], "fps": FPS, "total": 0,
        "items": {i: {"file": items[i]["file"], "fallback": items[i]["fallback"], "size": size,
                      "rotation": items[i]["rotation"]} for i, size in story["sizes"].items()},
        "beats": [{"action": m, "item": i, "line": line, "english": english}
                  for (m, i, line), english in zip(story["beats"], story["english"])],
        "wishlist": story["wishlist"], "credits": credits, "uncredited": unknown,
        "history": freeplay.history_line(story),
    }
    os.makedirs("approved", exist_ok=True)
    if os.path.exists("approved/voice.flac"):
        os.remove("approved/voice.flac")           # never pair an old voice with a new story
    save(plan)
    telegram("sendMessage", {"text": review_text(idea, source, story)[:4096]})

    clips = []
    for number, (_, _, line) in enumerate(story["beats"], 1):
        clips.append(say(key, line, TTS_MODELS))
        print(f"voiced line {number}/{len(story['beats'])}", flush=True)
    timed, total = lay_out([b[2] for b in story["beats"]], [c.astype(np.float32) / 32768 for c in clips], RATE,
                           [freeplay.MOVES[b[0]][1] for b in story["beats"]])
    for beat, timing in zip(plan["beats"], timed):
        beat.update(timing)
    plan["total"] = total
    audio, rate = sf.read("voice.wav", dtype="int16")
    sf.write("approved/voice.flac", audio, rate)
    save(plan)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "voice.wav", "voice.mp3"], check=True)
    telegram("sendAudio", {"caption": f"Narration, {total / FPS:.0f} seconds", "title": story["title"]},
             {"audio": "voice.mp3"})


if __name__ == "__main__":
    main()
