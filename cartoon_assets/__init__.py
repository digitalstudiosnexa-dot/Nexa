"""The code-drawn library. Every .py file in a folder here is one asset, found automatically.

places/  DESCRIPTION, draw(p), optional OUTDOOR
props/   DESCRIPTION, draw(p, x, y)            held by a person; (x, y) is the hand
actions/ DESCRIPTION, MOOD, arms(sx, sy, side, inward, t), optional extra(p, x, y, t) and bob(t)
plant/   DESCRIPTION, optional motion(t) -> (dx, dy), extra(p, x, base, t, size), EYES_SHUT
characters/ DESCRIPTION, VOICE, draw(p, x, floor, mouth, mood, t)     one guest per skit
vehicles/   DESCRIPTION, draw(p, x, ground, t), optional SKY           drives past, outdoors
effects/    DESCRIPTION, draw(p, t), optional OUTDOOR_ONLY             weather and surprises
"""
import importlib
import pkgutil
from pathlib import Path


def load(kind):
    folder = Path(__file__).parent / kind
    return {m.name: importlib.import_module(f"{__name__}.{kind}.{m.name}")
            for m in sorted(pkgutil.iter_modules([str(folder)]), key=lambda m: m.name)}


PLACES = load("places")
PROPS = load("props")
ACTIONS = load("actions")
PLANT = load("plant")
CHARACTERS = load("characters")
VEHICLES = load("vehicles")
EFFECTS = load("effects")
