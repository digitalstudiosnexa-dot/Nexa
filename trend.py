"""Trend scout: every 2 days, finds what is doing well in short videos and sends ideas to Telegram."""
import glob
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

from finish import CC0_BY, telegram
from story import ACTIONS

MODELS = ["gemini-flash-lite-latest", "gemini-3.5-flash-lite", "gemini-flash-latest"]
IDEAS = "ideas.md"      # everything suggested so far
THEME = "theme.txt"     # the top idea; prepare.py gives it to Gemini for daily stories
TRENDS = "https://trends.google.com/trending/rss?geo=US"
MOVES = ["walk to", "push", "carry", "sit on", "ride", "chase", "falls on him"]

PROMPT = """You scout ideas for a faceless vertical video channel. Each video is 60-90 s, 3D, with
one man, in a yard and a small town, told as a chain: "Your X... So you... But...".
{research}
Suggest 2 ideas that fit this format and that people are watching now. Family friendly.
No brands, real people, film or game characters.
Actions already built: {actions}
3D models already owned: {owned}
General moves planned next: {moves}
Do not repeat these earlier ideas: {past}
Reply with JSON only:
{{"ideas": [{{"title": "...", "niche": "...", "why": "one sentence on what you saw",
"lines": ["8 to 12 short story lines"], "models": [{{"name": "...", "search": "2 words"}}],
"moves": ["every movement needed that is not in the built actions"]}}]}}
"models" lists only models NOT already owned."""


def fetch(request):
    with urllib.request.urlopen(request, timeout=120) as reply:
        return reply.read().decode("utf-8", "replace")


def trending_words():
    try:
        page = fetch(urllib.request.Request(TRENDS, headers={"User-Agent": "Mozilla/5.0"}))
        return re.findall(r"<title>([^<]+)</title>", page)[1:21]
    except Exception as error:
        print(f"Trend list failed: {error}")
        return []


def parse(text):
    ideas = json.loads(text[text.index("{"):text.rindex("}") + 1])["ideas"][:2]
    for idea in ideas:
        idea["title"], idea["lines"][0], idea["niche"], idea["why"]  # all must be there
        idea.setdefault("models", [])
        idea.setdefault("moves", [])
    if not ideas:
        raise ValueError("no ideas")
    return ideas


def ask(key, prompt, search):
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    if search:
        body["tools"] = [{"google_search": {}}]
    for model in MODELS:
        request = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "x-goog-api-key": key})
        try:
            candidate = json.loads(fetch(request))["candidates"][0]
            text = "".join(p.get("text", "") for p in candidate["content"]["parts"])
            searched = bool(candidate.get("groundingMetadata", {}).get("webSearchQueries"))
            return parse(text), searched
        except Exception as error:
            print(f"{model} (search={search}) failed: {error}")
            time.sleep(10)
    return None, False


def message(idea):
    ready = not idea["models"] and not idea["moves"]
    text = [f"IDEA: {idea['title']}", f"Niche: {idea['niche']}", f"Why: {idea['why']}", ""]
    text += [f"{n}. {line}" for n, line in enumerate(idea["lines"][:12], 1)]
    if idea["models"]:
        text += ["", "Models to upload (GLB, under 25 MB, check it says CC Attribution):"]
        for m in idea["models"][:8]:
            query = urllib.parse.quote(str(m.get("search") or m["name"]))
            text.append(f"• {m['name']}: https://sketchfab.com/search?type=models&features=downloadable"
                        f"&licenses={CC0_BY}&q={query}")
    if idea["moves"]:
        text += ["", "Needs new code for: " + ", ".join(map(str, idea["moves"][:8]))]
    text += ["", "Status: possible with what you have." if ready else "Status: cannot be made yet."]
    return "\n".join(text)[:4000]


def main():
    # the workflow wakes daily; scheduled runs only work every second day
    if os.environ.get("EVENT") == "schedule" and int(time.time() // 86400) % 2:
        print("Rest day.")
        return
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        sys.exit("The GEMINI_API_KEY secret is missing.")
    past = []
    if os.path.exists(IDEAS):
        with open(IDEAS, encoding="utf-8") as f:
            past = [line[3:].strip() for line in f if line.startswith("## ")][-30:]
    owned = [re.sub(r"[_-]+", " ", os.path.basename(p)[:-4]) for p in glob.glob("assets/*.glb")]
    values = {"actions": "; ".join(what for what, _ in ACTIONS.values()), "owned": ", ".join(owned),
              "moves": ", ".join(MOVES), "past": "; ".join(past) or "(none)"}

    ideas, searched = ask(key, PROMPT.format(
        research="First search the web for short-video story and animation niches doing well this week.",
        **values), True)
    if not ideas or not searched:
        words = ", ".join(trending_words())
        fallback, _ = ask(key, PROMPT.format(
            research=f"Searches trending today (use only if suitable): {words or 'not available'}", **values), False)
        ideas = ideas or fallback
    if not ideas:
        sys.exit("No ideas: every Gemini request failed. See the log above.")

    source = "Based on a live web search." if searched else (
        "Note: live web search did not run, so treat these as guesses, not proven trends.")
    telegram("sendMessage", {"text": f"Trend scout: {len(ideas)} ideas. {source}",
                             "disable_web_page_preview": "true"})
    for idea in ideas:
        telegram("sendMessage", {"text": message(idea), "disable_web_page_preview": "true"})
    with open(IDEAS, "a", encoding="utf-8") as f:
        for idea in ideas:
            f.write(f"## {' '.join(str(idea['title']).split())}\n\n{message(idea)}\n\n")
    with open(THEME, "w", encoding="utf-8") as f:
        top = ideas[0]
        f.write(f"{top['title']} (niche: {top['niche']}). Why: {top['why']}\n"
                f"Suggested lines: {' / '.join(map(str, top['lines'][:12]))}\n"[:1500])


if __name__ == "__main__":
    main()
