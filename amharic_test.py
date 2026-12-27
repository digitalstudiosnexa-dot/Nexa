"""Sends a short Amharic sample in two Gemini voices to Telegram, to judge the sound."""
import base64
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
import wave

from finish import telegram

MODELS = ["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
VOICES = {"female": "Kore", "male": "Charon"}
TEXT = ("ዛሬ ጠዋት ከበር ውጭ አንድ ትልቅ መኪና አገኘህ። "
        "ስለዚህ መኪናው ላይ ወጥተህ ተቀመጥክ። "
        "ግን መኪናው በድንገት መንቀሳቀስ ጀመረ! "
        "አሁን ምን ታደርጋለህ?")


def speak(key, model, voice):
    """Returns (audio bytes, mime type)."""
    body = {"contents": [{"parts": [{"text": "Read this Amharic story aloud, lively and clear: " + TEXT}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    request = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(request, timeout=180) as reply:
        part = json.load(reply)["candidates"][0]["content"]["parts"][0]["inlineData"]
    return base64.b64decode(part["data"]), part.get("mimeType", "")


def main():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        sys.exit("The GEMINI_API_KEY secret is missing.")
    sent = 0
    for label, voice in VOICES.items():
        for model in MODELS:
            try:
                data, mime = speak(key, model, voice)
            except urllib.error.HTTPError as error:
                print(f"::warning::{model} {voice}: HTTP {error.code} {error.read().decode()[:600]}")
                continue
            except Exception as error:
                print(f"::warning::{model} {voice}: {error!r}")
                continue
            source = f"{label}.raw"
            with open(source, "wb") as f:
                f.write(data)
            if "pcm" in mime.lower() or "l16" in mime.lower():       # bare samples: add a WAV header
                rate = re.search(r"rate=(\d+)", mime)
                source = f"{label}.wav"
                with wave.open(source, "wb") as f:
                    f.setnchannels(1)
                    f.setsampwidth(2)
                    f.setframerate(int(rate[1]) if rate else 24000)
                    f.writeframes(data)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", source, f"{label}.mp3"], check=True)
            telegram("sendAudio", {"caption": f"Amharic test, {label} voice ({voice}, {model})",
                                   "title": f"Amharic {label}"}, {"audio": f"{label}.mp3"})
            print(f"::notice::Sent the {label} voice from {model}")
            sent += 1
            break
    if not sent:
        sys.exit("No Amharic audio could be made. See the warnings above.")


if __name__ == "__main__":
    main()
