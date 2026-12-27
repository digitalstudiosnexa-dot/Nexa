"""Trend scout: every 2 days, finds what is doing well in short videos and sends ideas to Telegram."""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

from finish import CC0_BY, telegram
from freeplay import MOVES, PLACES, load_items

MODELS = ["gemini-flash-lite-latest", "gemini-3.5-flash-lite", "gemini-flash-latest"]
IDEAS = "ideas.md"      # everything suggested so far
THEME = "theme.txt"     # both ideas; the video uses one per day
TRENDS = "https://trends.google.com/trending/rss?geo=US"
PROMPT = """You scout ideas for a faceless vertical video channel. Each video is 60-90 s, 3D, with
one man and a few objects, told as a chain: "You find... So you... But...".
{research}
Suggest 2 ideas that fit this format and that people are watching now. The two must be completely
different from each other in plot and main object. Family friendly.
No brands, real people, film or game characters.
The only things that can happen (moves): {actions}
Places: {places}
3D models already owned: {owned}
Do not repeat these earlier ideas: {past}
Reply with JSON only:
{{"ideas": [{{"title": "...", "niche": "...", "why": "one sentence on what you saw",
"lines": ["14 to 16 short story lines, each one possible with a move above"],
"models": [{{"name": "...", "search": "2 words"}}]}}]}}
"models" lists only objects NOT already owned, at most 2 per idea."""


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
    text = [f"IDEA: {idea['title']}", f"Niche: {idea['niche']}", f"Why: {idea['why']}", ""]
    text += [f"{n}. {line}" for n, line in enumerate(idea["lines"][:16], 1)]
    if idea["models"]:
        text += ["", "Models to upload (GLB, under 25 MB, check it says CC Attribution):"]
        for m in idea["models"][:8]:
            query = urllib.parse.quote(str(m.get("search") or m["name"]))
            text.append(f"• {m['name']}: https://sketchfab.com/search?type=models&features=downloadable"
                        f"&licenses={CC0_BY}&q={query}")
    if idea["models"]:
        text += ["", "Upload them to assets/ and they are used automatically. "
                     "Until then the video uses models you already have."]
    else:
        text += ["", "Status: possible with what you have."]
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
    owned = [item["name"] for item in load_items().values()]
    values = {"actions": "; ".join(move[0] for move in MOVES.values()), "owned": ", ".join(owned),
              "places": "; ".join(PLACES.values()), "past": "; ".join(past) or "(none)"}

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
        f.write("\n---\n".join(
            f"{i['title']} (niche: {i['niche']}). Why: {i['why']}\n"
            f"Suggested lines: {' / '.join(map(str, i['lines'][:15]))}"[:1500] for i in ideas) + "\n")


if __name__ == "__main__":
    main()
