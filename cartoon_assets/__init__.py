"""The code-drawn library. Every .py file in a folder here is one asset, found automatically.

places/  DESCRIPTION, draw(p)
props/   DESCRIPTION, draw(p, x, y)            held by a person; (x, y) is the hand
actions/ DESCRIPTION, MOOD, arms(sx, sy, side, inward, t), optional extra(p, x, y, t) and bob(t)
plant/   DESCRIPTION, optional motion(t) -> (dx, dy), extra(p, x, base, t, size), EYES_SHUT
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
