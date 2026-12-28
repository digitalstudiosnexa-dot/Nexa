"""Joins the frames, adds captions and voice, and sends the result to Telegram.

MAKE=video (default) sends the video. MAKE=preview sends one sheet of test pictures.
"""
import json
import os
import re
import subprocess
import sys
import urllib.parse

FONT = "fonts/Anton-Regular.ttf"
SKIP_CREDITS = ("dewalt_", "nathan_")      # not used in the video
CC0_BY = "322a749bcfa841b29dff1e8a1bb74b0b"    # Sketchfab's id for CC Attribution


def run(args):
    if subprocess.run(args).returncode:
        sys.exit(f"{args[0]} failed (see above).")


def telegram(method, fields, files=None):
    token, chat = os.environ.get("TOKEN", "").strip(), os.environ.get("CHAT", "").strip()
    if not token or not chat:
        sys.exit("The TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID secret is missing.")
    args = ["curl", "-sS", "--fail-with-body", "--form-string", f"chat_id={chat}"]
    for name, value in fields.items():
        args += ["--form-string", f"{name}={value}"]
    for name, path in (files or {}).items():
        args += ["-F", f"{name}=@{path}"]
    reply = subprocess.run(args + [f"https://api.telegram.org/bot{token}/{method}"],
                           capture_output=True, text=True)
    if reply.returncode:
        sys.exit(f"Telegram refused {method}: {reply.stdout} {reply.stderr.replace(token, '***')}")
    print(f"Telegram: {method} sent")


def stamp(seconds):
    cs = round(seconds * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def captions(plan):
    """Up to three big words at a time, the spoken one in yellow."""
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Anton,128,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,9,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    if plan.get("language") == "am":            # Anton has no Ethiopic letters
        head = head.replace("Style: C,Anton,128,", "Style: C,Noto Sans Ethiopic,104,").replace(
            "&H80000000,0,0,0,0,", "&H80000000,-1,0,0,0,")
    events = []
    for beat in plan["beats"]:
        base = beat["start"] / plan["fps"]
        first, last = (base + v for v in beat["speech"])
        words = re.sub(r"[{}\\]", "", beat["line"]).upper().split()
        weight = [len(w) + 2 for w in words]
        times = [first]
        for w in weight:
            times.append(times[-1] + (last - first) * w / sum(weight))
        groups, group = [], []
        for i, word in enumerate(words):
            if group and (len(group) == 3 or len(" ".join(words[j] for j in group + [i])) > 15):
                groups.append(group)
                group = []
            group.append(i)
        groups.append(group)
        for group in groups:
            for i in group:
                end = times[i + 1] + (0.4 if i == len(words) - 1 else 0)
                text = " ".join(r"{\c&H00DEFF&}" + words[j] + r"{\c&HFFFFFF&}" if j == i else words[j]
                                for j in group)
                events.append(f"Dialogue: 0,{stamp(times[i])},{stamp(end)},C,,0,0,0,,{{\\pos(540,1490)}}{text}")
    with open("captions.ass", "w", encoding="utf-8") as f:
        f.write(head + "\n".join(events) + "\n")


def credits(extra=()):
    lines = []
    with open("assets/credits.txt", encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.startswith(SKIP_CREDITS):
                continue
            m = re.match(r'[^:]+: "(.+)" by (.+?)(?: \(http[^)]*\))?, CC-BY.*, (http\S+)', line)
            lines.append(f'"{m[1]}" by {m[2]}: {m[3]}' if m else line.strip())
    lines += extra
    return ("3D models, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), "
            "resized and edited:\n" + "\n".join(lines))


def main():
    with open("plan.json") as f:
        plan = json.load(f)

    if os.environ.get("MAKE", "video") == "preview":
        font = f"fontfile={FONT}:" if os.path.isfile(FONT) and os.path.getsize(FONT) > 0 else ""
        run(["ffmpeg", "-y", "-loglevel", "error", "-pattern_type", "glob", "-i", "out/beat_*.jpg", "-vf",
             f"scale=432:768,drawtext={font}text='%{{eif\\:n+1\\:d}}':x=14:y=10:fontsize=54:"
             "fontcolor=white:borderw=4,tile=5x4:padding=6", "-frames:v", "1", "sheet.jpg"])
        telegram("sendPhoto", {"caption": f"Test pictures: {plan['title']}"}, {"photo": "sheet.jpg"})
        return

    missing = [n for n in range(plan["total"]) if not os.path.exists(f"out/{n:05d}.jpg")]
    if missing:
        sys.exit(f"{len(missing)} frames are missing, first one {missing[0]}. A render job failed.")
    captions(plan)
    run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(plan["fps"]), "-i", "out/%05d.jpg",
         "-i", "voice.wav", "-vf", "scale=1080:1920:flags=lanczos,ass=captions.ass:fontsdir=fonts,format=yuv420p",
         "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-c:v", "libx264", "-preset", "medium",
         "-crf", "21", "-maxrate", "4500k", "-bufsize", "9000k", "-c:a", "aac", "-b:a", "160k",
         "-shortest", "-movflags", "+faststart", "final.mp4"])
    print(f"final.mp4: {os.path.getsize('final.mp4') / 1e6:.1f} MB")

    telegram("sendVideo", {"caption": plan["title"], "supports_streaming": "true",
                           "width": "1080", "height": "1920"}, {"video": "final.mp4"})
    telegram("sendMessage", {"text": "Paste into the post description:\n\n" + credits(plan.get("credits", []))[:3900]})
    if plan.get("uncredited"):
        telegram("sendMessage", {"text": "Before posting, find the creator of these models and credit them: "
                                 + ", ".join(plan["uncredited"])})
    if plan.get("wishlist"):
        links = "\n".join(
            f"• {w}: https://sketchfab.com/search?type=models&features=downloadable&licenses={CC0_BY}"
            f"&q={urllib.parse.quote(w)}" for w in plan["wishlist"])
        telegram("sendMessage", {"text": "New models would help the next stories:\n" + links +
                                 "\n\nDownload as GLB and upload to assets/. A file uploaded before 10:00 AM Addis "
                                 "can be used in that day's video. New files are used automatically."})


if __name__ == "__main__":
    main()
