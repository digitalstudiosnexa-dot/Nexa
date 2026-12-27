"""Free stories: no fixed plot. Gemini combines general moves with whatever models are in assets/.

Dropping a .glb into assets/ is enough: name, credit and size are worked out here.
Pure Python (no Blender, no TTS) so it can be tested anywhere.
"""
import datetime
import fnmatch
import json
import os
import re
import struct
import sys
import time
import urllib.request

# move: (what the viewer sees, shortest seconds, smallest size, largest size)  size = longest side, metres
MOVES = {
    "drops_in": ("the item falls from the sky and lands next to him", 4.0, 0.0, 9.0),
    "discover": ("he walks up to the item and stops in surprise", 4.0, 0.0, 9.0),
    "inspect": ("he crouches and looks closely at the item", 3.5, 0.0, 9.0),
    "push": ("he pushes the item across the ground", 4.5, 0.4, 9.0),
    "push_stuck": ("he pushes hard, it will not move, he falls down", 4.5, 0.4, 9.0),
    "carry": ("he picks the item up and walks away with it", 4.5, 0.0, 1.4),
    "throw": ("he picks the item up and throws it far away", 4.0, 0.0, 1.0),
    "comes_back": ("the item flies back and knocks him over", 4.0, 0.0, 1.5),
    "sit_on": ("he sits down on the item", 4.0, 0.35, 1.6),
    "stand_on": ("he climbs on top of the item and waves", 4.0, 0.5, 2.0),
    "ride": ("he rides on the item as it speeds along", 5.0, 0.5, 4.5),
    "chased_by": ("he runs away while the item races after him", 5.0, 0.0, 9.0),
    "chase": ("the item slides away by itself and he runs after it", 5.0, 0.0, 9.0),
    "falls_on": ("the item drops on him and knocks him flat", 4.0, 0.0, 2.5),
    "grows": ("the item grows giant while he stares up", 4.5, 0.0, 9.0),
    "shrinks": ("the item shrinks until it is tiny", 4.0, 0.0, 9.0),
    "multiply": ("many copies of the item pop up all around him", 4.5, 0.0, 9.0),
    "rain": ("lots of copies of the item fall from the sky", 4.5, 0.0, 2.0),
    "spins": ("the item spins wildly by itself and he backs away", 4.0, 0.0, 9.0),
    "flies_away": ("the item floats into the sky while he jumps for it", 4.5, 0.0, 9.0),
    "celebrate": ("he jumps for joy next to the item", 3.5, 0.0, 9.0),
    "shrug": ("he shrugs at the camera next to the item", 3.5, 0.0, 9.0),
    "run_off": ("he runs away and leaves the item behind", 4.0, 0.0, 9.0),
}
PLACES = {"yard": "his yard with a house and a fence", "field": "an open grass field", "street": "the town road"}
MOODS = {"day": "bright daytime", "golden": "warm evening sun", "dusk": "blue dusk"}

# files that build the world; they are never story items
WORLD = ("free_-_skybox*", "tree_animate*", "generic_passenger_car_pack*", "man_in_white*", "farm_house*",
         "wooden_fence*", "ladder_metallic_tool*", "dewalt_*", "nathan_*", "new_man*")
# models already in the repo for the scenery that can also star in a story: id -> (name, files, size)
BUILT_IN = {"ladder": ("ladder", "ladder_metallic_tool.glb", 1.6),
            "fence": ("wooden fence panel", "wooden_fence.glb", 2.4),
            "car": ("car", "generic_passenger_car_pack*.glb", 4.2)}
MODELS = ["gemini-flash-lite-latest", "gemini-3.5-flash-lite", "gemini-flash-latest"]
CATALOG = "assets/catalog.json"
HISTORY = "history.txt"


# ---------------------------------------------------------------- the models
def glb_info(path):
    """The title, author, licence and link that Sketchfab writes inside a GLB."""
    try:
        with open(path, "rb") as f:
            magic = f.read(12)[:4]
            length, _ = struct.unpack("<II", f.read(8))
            if magic != b"glTF":
                return {}
            extras = json.loads(f.read(length)).get("asset", {}).get("extras", {})
        return {k: str(v) for k, v in extras.items() if k in ("title", "author", "license", "source")}
    except (OSError, ValueError, struct.error):
        return {}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_") or "item"


def load_items(root="."):
    """Catalogued items, plus every other GLB dropped into assets/."""
    with open(os.path.join(root, CATALOG), encoding="utf-8") as f:
        entries = json.load(f)["story_items"]
    folder = os.path.join(root, "assets")
    items, used = {}, set()
    for item_id, entry in entries.items():
        filename = entry.get("file")
        path = os.path.join(folder, filename) if filename else None
        has_file = bool(path) and os.path.isfile(path) and os.path.getsize(path) > 0
        if filename:
            used.add(filename)
        items[item_id] = {"name": entry["name"], "file": filename if has_file else None,
                          "fallback": entry.get("fallback", "generic_prop"),
                          "size": float(entry.get("height", 1.0)),
                          "rotation": entry.get("rotation_degrees", [0, 0, 0]), "size_known": True}
    for item_id, (name, pattern, size) in BUILT_IN.items():
        found = sorted(n for n in os.listdir(folder) if fnmatch.fnmatch(n, pattern))
        if found and item_id not in items and found[0] not in used:
            items[item_id] = {"name": name, "file": found[0], "fallback": "generic_prop", "size": size,
                              "rotation": [0, 0, 0], "size_known": True}
    for filename in sorted(os.listdir(folder)):
        path = os.path.join(folder, filename)
        if (not filename.lower().endswith(".glb") or filename in used or os.path.getsize(path) == 0
                or any(fnmatch.fnmatch(filename.lower(), pattern) for pattern in WORLD)):
            continue
        name = re.sub(r"[_\-]+|\(\d+\)", " ", filename[:-4])
        name = " ".join(name.split())[:40] or "item"
        item_id = slug(name)
        while item_id in items:
            item_id += "_2"
        items[item_id] = {"name": name, "file": filename, "fallback": "generic_prop", "size": 1.0,
                          "rotation": [0, 0, 0], "size_known": False}
    return items


def credit_lines(item_ids, items, root="."):
    """(credit lines for the post, names of models with no credit information)."""
    path = os.path.join(root, "assets/credits.txt")
    written = ""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            written = f.read()
    lines, unknown = [], []
    for item_id in item_ids:
        filename = items[item_id]["file"]
        if not filename or any(row.startswith(filename + ":") for row in written.splitlines()):
            continue                          # drawn by code, or already in credits.txt
        info = glb_info(os.path.join(root, "assets", filename))
        if info.get("source") and info["source"] in written:
            continue
        if info.get("author") and info.get("license"):
            lines.append(f'"{info.get("title", items[item_id]["name"])}" by {info["author"]}, '
                         f'{info["license"]}: {info.get("source", "")}'.rstrip(": "))
        else:
            unknown.append(filename)
    return lines, unknown


# ---------------------------------------------------------------- the story
PROMPT = """You write a funny, surprising 3D vertical video story in second person, as a chain:
"You find... So you... But..." One man, no talking, one scene per line.

Each scene uses exactly one MOVE on one ITEM. Nothing else can be drawn.
MOVES:
{moves}
ITEMS (size = longest side in metres):
{items}
PLACES: {places}
MOODS: {moods}

Today's idea from our trend scout (adapt it to the moves and items; ignore parts that cannot be drawn):
{idea}
Stories already made, do something completely different in plot, main item and opening: {history}
{rules}
Rules:
- Exactly 15 scenes, at least 7 different moves, never the same move twice in a row.
- Use 1 to 3 items. Feature an item marked NEW if there is one.
- If an object in today's idea is not in ITEMS, use the stand-in the idea names and write about the stand-in.
- Respect each move's size limits. After flies_away, that item can only return with drops_in.
{wording}
- A line must describe only what its move shows. Call items by what they are.
- A clear beginning, rising trouble, and a surprising ending. Family friendly.
- For every item marked "size unknown", give its realistic longest side in "sizes".
- "wishlist": up to 3 objects (one or two words) that would make better future stories.
Reply with JSON only:
{{"title": "...", "place": "yard", "mood": "day", "sizes": {{"item_id": 0.8}},
"beats": [{{"move": "discover", "item": "item_id", "line": "..."}}], "wishlist": ["..."]}}"""


def read_history(path=HISTORY):
    """[(title, main item, opening move)] oldest first. Old lines hold only a title."""
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = [p.strip() for p in line.split("|")]
            if not parts[0]:
                continue
            extra = dict(p.split("=", 1) for p in parts[1:] if "=" in p)
            rows.append((parts[0], extra.get("main"), extra.get("opens")))
    return rows


def history_line(story):
    return f"{story['title']} | main={story['main']} | opens={story['beats'][0][0]}"


def size_of(item, guess):
    if item["size_known"]:
        return item["size"]
    try:
        value = float(guess)
    except (TypeError, ValueError):
        return item["size"]
    return min(4.0, max(0.15, value)) if value == value else item["size"]


def move_name(text):
    """Small slips such as "rides" or "sit on" still name a move."""
    name = str(text).strip().lower().replace(" ", "_")
    for candidate in (name, name.removesuffix("s"), name.removesuffix("es")):
        if candidate in MOVES:
            return candidate
    return text


def check(story, items, history, language="en"):
    """Return a clean story or raise ValueError saying what to fix."""
    place, mood = story.get("place"), story.get("mood")
    if place not in PLACES or mood not in MOODS:
        raise ValueError(f"place must be one of {list(PLACES)} and mood one of {list(MOODS)}")
    english = [" ".join(str(b.get("english", "")).split())[:120] for b in story["beats"]]
    if language == "am":
        for number, beat in enumerate(story["beats"], 1):
            if not re.search("[\u1200-\u137f]", str(beat.get("line", ""))):
                raise ValueError(f"scene {number}: the line must be Amharic in Ethiopic script")
    guesses = story.get("sizes") if isinstance(story.get("sizes"), dict) else {}
    beats, sizes, gone, last = [], {}, set(), None
    for number, beat in enumerate(story["beats"], 1):
        move, item_id = move_name(beat.get("move")), beat.get("item")
        line = " ".join(str(beat.get("line", "")).split())
        if move not in MOVES:
            raise ValueError(f"scene {number}: unknown move {move!r}")
        if item_id not in items:
            raise ValueError(f"scene {number}: unknown item {item_id!r}")
        sizes[item_id] = size_of(items[item_id], guesses.get(item_id))
        _, _, low, high = MOVES[move]
        if not low <= sizes[item_id] <= high:
            raise ValueError(f"scene {number}: {move} needs a size from {low} to {high} m, "
                             f"{item_id} is {sizes[item_id]} m")
        if item_id in gone and move != "drops_in":
            raise ValueError(f"scene {number}: {item_id} flew away; only drops_in can bring it back")
        gone.discard(item_id)
        if move == "flies_away":
            gone.add(item_id)
        if move == last:
            raise ValueError(f"scene {number}: {move} twice in a row")
        if not 0 < len(line) <= 70:
            raise ValueError(f"scene {number}: the line must be 1 to 70 characters")
        last = move
        beats.append((move, item_id, line))
    if not 12 <= len(beats) <= 18:
        raise ValueError(f"need 15 scenes, got {len(beats)}")
    if len({b[0] for b in beats}) < 7:
        raise ValueError("use at least 7 different moves")
    if len(sizes) > 3:
        raise ValueError("use at most 3 items")
    used = [b[1] for b in beats]
    main = max(sizes, key=used.count)
    if not items[main]["file"] and sum(1 for i in items.values() if i["file"]) > 1:
        raise ValueError(f"{main} is only drawn by code; make a real model the main item")
    if history:
        _, last_main, last_open = history[-1]
        if len(items) > 1 and main == last_main:
            raise ValueError(f"the last video was about {main}; pick another main item")
        if beats[0][0] == last_open:
            raise ValueError(f"the last video opened with {last_open}; open differently")
    wishlist = [" ".join(str(w).split())[:40] for w in story.get("wishlist", []) if str(w).strip()]
    return {"title": " ".join(str(story.get("title") or "New story").replace("|", " ").split())[:80],
            "place": place, "mood": mood, "beats": beats, "sizes": sizes, "main": main,
            "wishlist": wishlist[:3], "english": english}


def addis_today():
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)).date()


def read_ideas(path="theme.txt"):
    """The scout's saved ideas, separated by ---."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [part.strip() for part in f.read().split("\n---\n") if part.strip()]


def todays_idea(path="theme.txt", today=None):
    """The idea the scout dated for today. Old undated files take turns by day."""
    today = today or addis_today()
    ideas = read_ideas(path)
    dated = [i for i in ideas if i.startswith("date: ")]
    if dated:
        ideas = [i for i in dated if i.startswith(f"date: {today.isoformat()}")]
    return ideas[today.toordinal() % len(ideas)] if ideas else "(none: invent your own)"


WORDING = {
    "en": "- Each line: simple English, at most 10 words, no emojis, brands or real people.",
    "am": "- Each line and the title: natural, everyday spoken Amharic in Ethiopic script, at most 10 words, "
          "no emojis, brands or real people. Speak to a man as \"you\". It must sound like a native "
          "storyteller, not a translation.\n- Add to every scene an \"english\" field with its meaning.",
}


def build_prompt(items, history, idea, problem="", language="en"):
    featured = {main for _, main, _ in history}
    listing = []
    for item_id, item in items.items():
        size = f"{item['size']} m" if item["size_known"] else "size unknown"
        drawn = "" if item["file"] else ", drawn by code (only if no real model fits)"
        banned = [m for m, (_, _, low, high) in MOVES.items() if item["size_known"] and not low <= item["size"] <= high]
        never = f". NEVER use with it: {', '.join(banned)}" if banned else ""
        listing.append(f"- {item_id}: {item['name']}, {size}{drawn}{'' if item_id in featured else ', NEW'}{never}")
    moves = [f"- {name}: {what}" + (f" (item size {low} to {high} m)" if low > 0 or high < 9 else "")
             for name, (what, _, low, high) in MOVES.items()]
    past = "; ".join(f"{t} (item {m}, opened with {o})" if m else t for t, m, o in history[-30:])
    return PROMPT.format(
        moves="\n".join(moves), items="\n".join(listing),
        places=", ".join(f"{k} ({v})" for k, v in PLACES.items()),
        moods=", ".join(f"{k} ({v})" for k, v in MOODS.items()),
        idea=idea, history=past or "(none yet)", wording=WORDING[language],
        rules=f"Your last answer was rejected: {problem}. Fix that." if problem else "")


def request_story(key, model, prompt):
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 1.15}}
    request = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(request, timeout=90) as reply:
        parts = json.load(reply)["candidates"][0]["content"]["parts"]
    return json.loads("".join(p.get("text", "") for p in parts))


def write_story(key, items, ask=request_story, wait=20, language="en", idea=None, models=MODELS, rounds=3):
    if not items:
        sys.exit("No story models found in assets/.")
    history, idea, problem = read_history(), idea or todays_idea(), ""
    for attempt in range(rounds):
        for model in models:
            try:
                reply = ask(key, model, build_prompt(items, history, idea, problem, language))
                return check(reply, items, history, language)
            except Exception as error:
                problem = str(error)[:300]
                print(f"{model} failed: {problem}")
        time.sleep(wait)
    sys.exit("Gemini could not write a usable story. See the messages above.")
