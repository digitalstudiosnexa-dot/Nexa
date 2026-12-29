"""What the cartoon can show. cartoon_render.py draws exactly these."""
import re

from cartoon_assets import ACTIONS, PLACES, PLANT, PROPS

SETTINGS = tuple(PLACES)
PEOPLE = ("man", "woman")
PEOPLE_ACTIONS = ("talk", "proud", "point", "laugh", "shocked", "shrug", "sad", *ACTIONS)
PLANT_ACTIONS = {
    "talk": "the plant opens its eyes and speaks",
    "jump": "the plant hops on its stool while speaking",
    "grow": "the plant grows much bigger and stays big",
    "leave": "the plant grows legs, takes a suitcase and walks out (last line only)",
    **{name: asset.DESCRIPTION for name, asset in PLANT.items()},
}

SAMPLE = {
    "title": "ተክሉ በቃኝ አለ",
    "setting": "living_room",
    "beats": [
        {"speaker": "man", "action": "proud", "line": "በየቀኑ ከአትክልቴ ጋር አወራለሁ።"},
        {"speaker": "woman", "action": "talk", "line": "ውይ ደስ ሲል! ታዲያ እያደገ ነው?"},
        {"speaker": "plant", "action": "leave", "line": "እኔ ቤት ልለቅ ነው።"},
    ],
}


def check(story):
    """Return a clean copy of the skit, or raise ValueError saying what to fix."""
    if story.get("setting") not in SETTINGS:
        raise ValueError(f"setting must be one of {SETTINGS}")
    beats, grown = [], False
    for beat in story["beats"]:
        speaker, action = beat.get("speaker"), beat.get("action")
        line = " ".join(str(beat.get("line", "")).split())
        if speaker in PEOPLE:
            allowed = PEOPLE_ACTIONS
        elif speaker == "plant":
            allowed = tuple(PLANT_ACTIONS)
        else:
            raise ValueError(f"unknown speaker {speaker!r}")
        if action not in allowed:
            raise ValueError(f"{speaker} cannot do {action!r}")
        if not 0 < len(line) <= 70:
            raise ValueError("every line must be 1 to 70 characters")
        if not re.search("[\u1200-\u137f]", line) or re.search("[A-Za-z]", line):
            raise ValueError(f"line must be Amharic in Ethiopic script only: {line!r}")
        if action == "leave" and grown:
            raise ValueError("a grown plant cannot leave")
        grown = grown or action == "grow"
        clean = {"speaker": speaker, "action": action, "line": line}
        prop = beat.get("prop")
        if prop:
            if speaker not in PEOPLE or prop not in PROPS:
                raise ValueError(f"{speaker} cannot hold {prop!r}")
            if action in ACTIONS:                            # gestures need both hands
                raise ValueError(f"no prop with the gesture {action!r}")
            clean["prop"] = prop
        beats.append(clean)
    if not 3 <= len(beats) <= 6:
        raise ValueError(f"need 3 to 6 lines, got {len(beats)}")
    if beats[0]["speaker"] == "plant":
        raise ValueError("a person must speak first")
    if beats[-1]["speaker"] != "plant":
        raise ValueError("the plant must say the last line")
    if any(b["action"] == "leave" for b in beats[:-1]):
        raise ValueError("leave is only allowed on the last line")
    return {"title": " ".join(str(story.get("title") or "New skit").split())[:80],
            "setting": story["setting"], "beats": beats}
