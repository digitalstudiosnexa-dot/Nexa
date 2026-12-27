# Story item models

Add an item model as `assets/<model>.glb`, then add an entry under
`story_items` in `catalog.json`:

```json
"robot": {
  "name": "small robot",
  "file": "robot.glb",
  "fallback": "generic_prop",
  "height": 1.2,
  "rotation_degrees": [0, 0, 0],
  "tether": false
}
```

`height` is the target longest dimension in metres. `rotation_degrees` turns
the model before rendering. If the GLB is missing or empty, the catalogued fallback is drawn
instead; `generic_prop` is a simple placeholder, not a generated copy of the
model. Supported fallback generators are defined in `scene_assets.py`.

Add the model's attribution to `credits.txt`. The story can only use actions
already implemented in `story.py`; adding a new kind of movement requires
code changes. Gemini writes story text, not executable Blender code.

Commit and push the GLB and catalog entry before the scout runs at 06:30 UTC
if you want the scout to recognize the model. The video workflow starts at
07:17 UTC; a model pushed after scouting but before video generation can still
be used by that day's video. A model pushed after a run starts is picked up by
the next run.
