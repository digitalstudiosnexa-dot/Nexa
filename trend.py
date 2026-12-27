"""Trend scout: every 2 days, finds what is doing well in short videos and sends ideas to Telegram."""
import datetime
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

from finish import CC0_BY, telegram
from freeplay import MOVES, PLACES, addis_today, load_items, read_ideas, slug

MODELS = ["gemini-flash-lite-latest", "gemini-3.5-flash-lite", "gemini-flash-latest"]
IDEAS = "ideas.md"      # everything suggested so far
THEME = "theme.txt"     # dated ideas; the video takes the one for its day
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
"models": [{{"name": "...", "search": "2 words", "use_instead": "one owned model name"}}]}}]}}
"models" lists only objects NOT already owned, at most 2 per idea. "use_instead" is the owned
model that can play that part if the new one does not arrive in time."""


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


def day_name(date):
    return f"{date:%a} {date.day} {date:%b}"


def wanted(idea, owned):
    """The new models an idea needs, each with a file name and an owned stand-in."""
    out = []
    for m in idea["models"][:2]:
        stand_in = m.get("use_instead")
        out.append({"name": str(m["name"]), "file": slug(str(m["name"])) + ".glb",
                    "search": str(m.get("search") or m["name"]),
                    "use_instead": stand_in if stand_in in owned else owned[0]})
    return out


def message(idea, date, owned):
    """The request sent to Telegram: what to upload, by when, and what happens otherwise."""
    text = [f"IDEA for {day_name(date)}: {idea['title']}", f"Niche: {idea['niche']}", f"Why: {idea['why']}", ""]
    text += [f"{n}. {line}" for n, line in enumerate(idea["lines"][:16], 1)]
    models = wanted(idea, owned)
    if models:
        text += ["", f"UPLOAD BY {day_name(date)}, 10:00 AM Addis (video starts about 10:17).",
                 "GitHub > assets/ > Add file. GLB under 25 MB, CC Attribution:"]
        for m in models:
            text += [f"• {m['name']}, save as {m['file']}",
                     f"  https://sketchfab.com/search?type=models&features=downloadable&licenses={CC0_BY}"
                     f"&q={urllib.parse.quote(m['search'])}",
                     f"  Not uploaded in time: your {m['use_instead']} is used."]
    else:
        text += ["", "Nothing to upload: it uses models you already have."]
    return "\n".join(text)[:4000]


def saved(idea, date, owned):
    """One section of theme.txt."""
    lines = [f"date: {date.isoformat()}", f"{idea['title']} (niche: {idea['niche']}). Why: {idea['why']}",
             f"Suggested lines: {' / '.join(map(str, idea['lines'][:16]))}"]
    lines += [f"Object: {m['name']} ({m['file']}); if not in ITEMS, use: {m['use_instead']}"
              for m in wanted(idea, owned)]
    return "\n".join(lines)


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

    today = addis_today()
    dates = [today + datetime.timedelta(days=n + 1) for n in range(len(ideas))]
    source = "Based on a live web search." if searched else (
        "Note: live web search did not run, so treat these as guesses, not proven trends.")
    telegram("sendMessage", {"text": f"Trend scout: {len(ideas)} ideas. {source}",
                             "disable_web_page_preview": "true"})
    keep = [i for i in read_ideas(THEME) if i.startswith(f"date: {today.isoformat()}")]
    for idea, date in zip(ideas, dates):
        telegram("sendMessage", {"text": message(idea, date, owned), "disable_web_page_preview": "true"})
    with open(IDEAS, "a", encoding="utf-8") as f:
        for idea, date in zip(ideas, dates):
            f.write(f"## {' '.join(str(idea['title']).split())}\n\n{message(idea, date, owned)}\n\n")
    with open(THEME, "w", encoding="utf-8") as f:
        f.write("\n---\n".join(keep + [saved(i, d, owned) for i, d in zip(ideas, dates)]) + "\n")


if __name__ == "__main__":
    main()
