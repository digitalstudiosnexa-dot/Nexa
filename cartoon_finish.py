"""Joins the cartoon frames, adds captions and voices, and sends the result to Telegram."""
import json
import os
import re
import sys

from cartoon_assets import VEHICLES
from finish import run, stamp, telegram

FONT_NAME = "Noto Sans Ethiopic"
COLOURS = {"man": "&H0078F0B4", "woman": "&H00BE8CFF", "plant": "&H0030E0FF"}   # ASS is BGR


def chunks(line, limit=24):
    groups, group = [], []
    for word in line.split():
        if group and len(" ".join(group + [word])) > limit:
            groups.append(group)
            group = []
        group.append(word)
    return groups + [group]


def two_lines(words, limit=13):
    text = " ".join(words)
    if len(text) <= limit or len(words) < 2:
        return text
    cut = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
    return " ".join(words[:cut]) + r"\N" + " ".join(words[cut:])


def captions(plan, path="captions.ass", whole=False):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,{FONT_NAME},128,&H00FFFFFF,&H00FFFFFF,&H00141014,&H00141014,-1,0,0,0,100,100,0,0,1,10,0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for beat in plan["beats"]:
        base = beat["start"] / plan["fps"]
        first, last = (base + v for v in beat["speech"])
        text = re.sub(r"[{}\\]", "", beat["line"])
        groups = [text.split()] if whole else chunks(text)
        total = sum(len(" ".join(g)) for g in groups) or 1
        vehicle = VEHICLES.get(beat.get("vehicle"))
        y = 440 if vehicle and not getattr(vehicle, "SKY", False) else 1570   # clear of the road
        at = first
        for i, group in enumerate(groups):
            end = at + (last - first) * len(" ".join(group)) / total
            hold = end + (0.35 if i == len(groups) - 1 else 0)
            text = r"{\pos(540," + str(y) + r")\c" + COLOURS.get(beat["speaker"], "&H00FFD278") + "&}" + two_lines(group)
            events.append(f"Dialogue: 0,{stamp(at)},{stamp(hold)},C,,0,0,0,,{text}")
            at = end
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(events) + "\n")


def encode(plan):
    captions(plan)
    run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(plan["fps"]), "-i", "out/%05d.jpg",
         "-i", "voice.wav", "-vf", "ass=captions.ass,format=yuv420p", "-af", "loudnorm=I=-16:TP=-1.5",
         "-ar", "48000", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac",
         "-b:a", "160k", "-shortest", "-movflags", "+faststart", "final.mp4"])


def sheet(plan):
    """One picture per line, each with its whole caption, side by side in sheet.jpg."""
    for i, beat in enumerate(plan["beats"]):
        still = f"out/beat_{i:02d}.jpg"
        if not os.path.exists(still):
            sys.exit(f"Preview picture {still} is missing.")
        one = {"fps": 1, "beats": [{**beat, "line": beat["line"], "start": 0, "speech": [0, 5]}]}
        captions(one, "still.ass", whole=True)
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", still, "-vf", "ass=still.ass", "-frames:v", "1",
             "-q:v", "3", f"captioned_{i:02d}.jpg"])
    count = len(plan["beats"])
    columns = min(3, count)
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", "captioned_%02d.jpg", "-vf",
         f"scale=540:960,tile={columns}x{-(-count // columns)}:padding=8", "-frames:v", "1",
         "-q:v", "3", "sheet.jpg"])


def main():
    with open("plan.json", encoding="utf-8") as f:
        plan = json.load(f)
    script = "\n".join(f"{b['speaker']}: {b['line']}" for b in plan["beats"])

    if os.environ.get("PREVIEW") == "true":
        sheet(plan)
        telegram("sendPhoto", {"caption": f"Test pictures: {plan['title']}\n\n{script}"[:1000]},
                 {"photo": "sheet.jpg"})
        return

    missing = [n for n in range(plan["total"]) if not os.path.exists(f"out/{n:05d}.jpg")]
    if missing:
        sys.exit(f"{len(missing)} frames are missing, first one {missing[0]}. A render job failed.")
    encode(plan)
    print(f"final.mp4: {os.path.getsize('final.mp4') / 1e6:.1f} MB")
    telegram("sendVideo", {"caption": plan["title"], "supports_streaming": "true",
                           "width": "1080", "height": "1920"}, {"video": "final.mp4"})
    with open("cartoon_history.txt", "a", encoding="utf-8") as f:
        f.write(f"{plan['title']}: {plan['beats'][0]['line']}\n")


if __name__ == "__main__":
    main()
