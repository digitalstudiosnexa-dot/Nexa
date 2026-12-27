"""Where the man, the items and the camera are for every move. Pure Python, no Blender.

Positions are (x, y, z) in metres in "stage" space: the camera looks from -y toward +y,
and yaw 0 means facing the camera. free_scene.py places the stage in the world.
"""
import copy
import math
import random

LIMIT = 4.5                  # action stays inside x = -LIMIT..LIMIT
SPEED = 1.2                  # walking, m/s; matches actor.Actor.speed


def clip(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def ease(t, a=0.0, b=1.0):
    x = clip((t - a) / (b - a))
    return x * x * (3 - 2 * x)


def lerp(a, b, w):
    return a + (b - a) * w


def mix3(a, b, w):
    return tuple(lerp(i, j, w) for i, j in zip(a, b))


def facing(dx, dy):
    return math.atan2(dx, -dy)


def pose_at(keys, t):
    """keys: [(time, pose name), ...] -> (pose a, pose b, blend)."""
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            return a, b, ease(t, t0, t1)
    return keys[-1][1], keys[-1][1], 1.0


def start_state(beats, dims):
    """Everything waits to one side; each item's first move places it."""
    items = {}
    for n, item_id in enumerate(dict.fromkeys(b["item"] for b in beats)):
        side = (1.4 + dims[item_id][0] / 2) * (1 if n % 2 == 0 else -1)
        items[item_id] = {"pos": (clip(side, -LIMIT, LIMIT), 0.6 * n, 0.0), "rot": (0.0, 0.0, 0.0),
                          "scale": 1.0, "visible": False}
    return {"man": (-1.0, 0.0, 0.0), "items": items}


def man(pos, yaw=0.0, pose="stand", walk=False, walk_time=0.0, pitch=0.0, roll=0.0, ground="feet"):
    if isinstance(pose, str):
        pose = (pose, pose, 1.0)
    return {"pos": pos, "yaw": yaw, "pose": pose, "walk": walk, "walk_time": walk_time,
            "pitch": pitch, "roll": roll, "ground": ground}


def frame_camera(points, angle, lens=32.0, rise=0.28):
    """Aim at everything in `points` from `angle` degrees and back off until it all fits a 9:16 frame."""
    lo = [min(p[i] for p in points) for i in range(3)]
    hi = [max(p[i] for p in points) for i in range(3)]
    centre = [(a + b) / 2 for a, b in zip(lo, hi)]
    half_w = math.hypot(hi[0] - lo[0], (hi[1] - lo[1]) * 0.5) / 2 + 0.35
    half_h = (hi[2] - lo[2]) / 2 + 0.35
    tan_v = 18.0 / lens                          # 36 mm sensor, vertical fit
    tan_h = tan_v * 9 / 16
    distance = clip(max(half_w / tan_h, half_h / tan_v) * 1.12 + (hi[1] - lo[1]) / 2, 3.4, 16.0)
    a = math.radians(angle)
    target = (centre[0], centre[1], centre[2] + half_h * 0.12)     # leaves room for captions below
    pos = (centre[0] + math.sin(a) * distance, centre[1] - math.cos(a) * distance,
           max(0.45, centre[2] + distance * rise * 0.5))
    return {"pos": pos, "target": target, "lens": lens, "shake": 0.0}


def keep_close(camera, reach):
    """Camera position and lens when it may not stand more than `reach` from its target."""
    distance = math.dist(camera["pos"], camera["target"])
    if distance <= reach:
        return camera["pos"], camera["lens"]
    w = reach / distance
    return mix3(camera["target"], camera["pos"], w), max(18.0, camera["lens"] * w)


def outline(at, dims, scale=1.0):
    """Corner points of an item standing at `at`."""
    w, d, h = (v * scale for v in dims)
    return [(at[0] - w / 2, at[1] - d / 2, at[2]), (at[0] + w / 2, at[1] + d / 2, at[2] + h)]


def person(at, height=1.8):
    return [(at[0] - 0.4, at[1], at[2]), (at[0] + 0.4, at[1], at[2] + height)]


def play(move, item_id, state, dims, t, seconds, seed=0):
    """One frame of one move. Returns (frame, state afterwards if this were the last frame)."""
    after = copy.deepcopy(state)
    item = after["items"][item_id]
    w, d, h = dims[item_id]
    ix, iy, _ = item["pos"]
    ix = clip(ix, -LIMIT + 1, LIMIT - 1)
    home = (ix, iy, 0.0)
    side = -1.0 if ix >= 0 else 1.0              # the man works from the middle side
    near = (clip(ix + side * (w / 2 + 0.55), -LIMIT, LIMIT), iy - 0.1, 0.0)
    toward = facing(ix - near[0], 0.0)           # facing the item
    s = t * seconds
    rng = random.Random(seed)
    angle = rng.choice((-24, -12, 0, 12, 24))
    item.update(pos=home, rot=(0.0, 0.0, 0.0), scale=1.0, visible=True)
    copies, points = [], None
    who = man(near, toward)
    rise, lens, shake = 0.28, 32.0, 0.0

    if move == "drops_in":
        u = clip(t / 0.45)
        z = 9.0 * (1 - u * u)
        item["pos"] = (ix, iy, z)
        start = (clip(near[0] + side * 0.6, -LIMIT, LIMIT), near[1], 0.0)
        who = man(start, toward, pose_at([(0, "stand"), (0.35, "look_up"), (0.52, "crouch"), (0.75, "stand")], t))
        shake = 0.05 * max(0.0, 1 - abs(t - 0.48) / 0.08)
        points = person(start) + outline(home, dims[item_id]) + [(ix, iy, 3.0 * (1 - ease(t, 0.3, 0.6)) + h)]
    elif move == "discover":
        start = (clip(near[0] + side * 2.6, -LIMIT, LIMIT), near[1] - 0.5, 0.0)
        length = math.dist(start, near)
        go = min(seconds * 0.6, length / SPEED)
        u = clip(s / max(go, 0.01))
        pos = mix3(start, near, u)
        if u < 1:
            who = man(pos, facing(near[0] - start[0], near[1] - start[1]), walk=True, walk_time=s)
        else:
            who = man(near, toward, pose_at([(0.6, "stand"), (0.78, "shrug"), (1, "shrug")], t))
        points = person(pos) + person(near) + outline(home, dims[item_id])
    elif move == "inspect":
        who = man(near, toward, pose_at([(0, "stand"), (0.3, "crouch"), (0.8, "crouch"), (1, "stand")], t))
        points = person(near) + outline(home, dims[item_id])
        lens, angle = 40.0, angle * 2
    elif move in ("push", "push_stuck"):
        direction = -side                        # away from him
        start = (clip(ix - direction * (w / 2 + 0.45), -LIMIT, LIMIT), iy, 0.0)
        heading = facing(direction, 0.0)
        if move == "push":
            room = max(0.0, LIMIT - direction * ix)
            moved = min(1.8, room) * ease(t, 0.15, 0.95)
            item["pos"] = (ix + direction * moved, iy, 0.0)
            pos = (start[0] + direction * moved, start[1], 0.0)
            who = man(pos, heading, "reach", walk=False, pitch=12 * ease(t, 0, 0.15))
            if 0.15 < t < 0.95:
                who = man(pos, heading, "reach", walk=True, walk_time=s * 0.7, pitch=12)
            points = person(pos) + person(start) + outline(item["pos"], dims[item_id])
        else:
            strain = math.sin(s * 22) * 0.012 * (t < 0.6)
            item["pos"] = (ix + strain, iy, 0.0)
            fall = ease(t, 0.62, 0.82)
            pos = (start[0] - direction * 0.6 * fall, start[1], 0.0)
            who = man(pos, heading, pose_at([(0, "reach"), (0.6, "reach"), (0.72, "jump"), (0.86, "sit")], t),
                      pitch=12 * (1 - fall))
            points = person(pos) + outline(home, dims[item_id])
        angle = rng.choice((-10, 0, 10))
    elif move == "carry":
        lift = ease(t, 0.12, 0.32)
        direction = side
        travel = min(2.0, max(0.0, LIMIT - direction * near[0])) * ease(t, 0.36, 1.0)
        pos = (near[0] + direction * travel, near[1], 0.0)
        heading = toward if t < 0.36 else facing(direction, -0.4)
        held = (pos[0] + math.sin(heading) * (0.3 + d / 2), pos[1] - math.cos(heading) * (0.3 + d / 2), 0.85)
        item["pos"] = mix3(home, held, lift)
        who = man(pos, heading, pose_at([(0, "stand"), (0.12, "crouch"), (0.32, "carry"), (1, "carry")], t),
                  walk=False)
        if t > 0.36:
            who = man(pos, heading, "carry", walk=True, walk_time=s)
        points = person(pos) + outline(item["pos"], dims[item_id])
        after_pos = (pos[0] + direction * (w / 2 + 0.3), pos[1], 0.0)
        if t >= 1:
            item["pos"] = after_pos              # put down for the next scene
    elif move == "throw":
        direction = -side
        u = clip((t - 0.45) / 0.5)
        hand = (near[0], near[1] - 0.2, 1.7)
        lift = ease(t, 0.08, 0.35)
        if u <= 0:
            item["pos"] = mix3(home, hand, lift)
        else:
            item["pos"] = (near[0] + direction * 9 * u, near[1], 1.7 + 6 * u - 7 * u * u)
            item["rot"] = (0.0, u * 9 * direction, 0.0)
        who = man(near, facing(direction, -0.3),
                  pose_at([(0, "stand"), (0.1, "crouch"), (0.35, "reach"), (0.45, "jump"), (0.7, "stand")], t))
        points = person(near) + outline(home, dims[item_id]) + [(near[0] + direction * 2.5, near[1], 3.2)]
        if t >= 1:
            item.update(pos=(clip(near[0] + direction * 3, -LIMIT, LIMIT), iy, 0.0), rot=(0.0, 0.0, 0.0))
    elif move == "comes_back":
        pos = (near[0], near[1], 0.0)
        u = clip(t / 0.55)
        start = (pos[0] - side * 8, pos[1], 4.0)
        hit = (pos[0] - side * 0.3, pos[1], 0.9)
        rest = (clip(pos[0] - side * (w / 2 + 0.7), -LIMIT, LIMIT), pos[1], 0.0)
        if u < 1:
            item["pos"], item["rot"] = mix3(start, hit, u), (0.0, -u * 10 * side, 0.0)
        else:
            item["pos"] = mix3(hit, rest, ease(t, 0.55, 0.75))
        down = ease(t, 0.55, 0.75)
        who = man((pos[0] + side * 0.5 * down, pos[1], 0.0), facing(-side, -0.3),
                  pose_at([(0, "stand"), (0.45, "stand"), (0.6, "jump"), (0.8, "sit"), (1, "sit")], t))
        shake = 0.05 * max(0.0, 1 - abs(t - 0.57) / 0.08)
        points = person(pos) + outline(rest, dims[item_id]) + [(pos[0] - side * 2, pos[1], 2.6)]
    elif move in ("sit_on", "stand_on"):
        top = h
        start = (ix + side * (w / 2 + 0.6), iy - d / 2 - 0.2, 0.0)
        u = ease(t, 0.1, 0.5)
        seat = (ix, iy - d * 0.12, top)
        pos = mix3(start, seat, u)
        pos = (pos[0], pos[1], pos[2] + 0.45 * math.sin(math.pi * u))
        if move == "sit_on":
            who = man(pos, 0.0, pose_at([(0, "stand"), (0.45, "crouch"), (0.6, "perch"), (1, "perch")], t),
                      ground="seat" if t > 0.55 else "feet")
        else:
            who = man(pos, 0.0, pose_at([(0, "stand"), (0.45, "crouch"), (0.65, "stand"), (0.8, "wave_up")], t))
        points = person(start) + outline(home, dims[item_id]) + person((ix, iy, top))
    elif move == "ride":
        direction = side
        begin = clip(ix - direction * 2.2, -LIMIT + 0.6, LIMIT - 0.6)
        end = direction * (LIMIT - 0.6)
        x = lerp(begin, end, ease(t, 0.05, 0.98))
        bump = abs(math.sin(s * 9)) * 0.06
        top = h
        item["pos"] = (x, iy, bump)
        item["rot"] = (0.0, math.sin(s * 7) * 0.05, 0.0)
        who = man((x, iy - d * 0.12, top + bump), facing(direction, -0.35), "perch", ground="seat",
                  roll=8 * math.sin(s * 5))
        points = person((x, iy, top)) + outline((x, iy, 0), dims[item_id])
        angle, rise = -18 * direction, 0.22
        if t >= 1:
            item["pos"] = (x, iy, 0.0)
    elif move in ("chased_by", "chase"):
        direction = side
        reach = LIMIT - 0.3
        lead = clip(near[0] - direction * 0.5, -reach, reach)
        x = lerp(lead, direction * reach, ease(t, 0.05, 0.95))
        gap = w / 2 + 1.4
        hop = abs(math.sin(s * 7)) * 0.3
        if move == "chased_by":
            runner, thing = x, x - direction * gap * (1.25 - 0.45 * t)
        else:
            thing, runner = x, x - direction * gap * lerp(0.75, 1.0, ease(t, 0.0, 0.3))
        item["pos"] = (thing, iy, hop)
        item["rot"] = (0.0, direction * math.sin(s * 7) * 0.12, 0.0)
        who = man((runner, iy - 0.1, 0.0), facing(direction, -0.25), walk=True, walk_time=s * 2.2, pitch=10)
        points = person((runner, iy, 0)) + outline((thing, iy, 0), dims[item_id])
        angle, rise = -20 * direction, 0.24
        if t >= 1:
            item.update(pos=(thing, iy, 0.0), rot=(0.0, 0.0, 0.0))
    elif move == "falls_on":
        spot = (near[0], near[1], 0.0)
        u = clip(t / 0.5)
        z = lerp(8.0, 1.5, u * u)
        roll_off = ease(t, 0.55, 0.8)
        rest = (clip(spot[0] + side * (w / 2 + 0.6), -LIMIT, LIMIT), spot[1], 0.0)
        item["pos"] = (spot[0], spot[1], z) if t < 0.5 else mix3((spot[0], spot[1], 1.0), rest, roll_off)
        who = man(spot, 0.0, pose_at([(0, "look_up"), (0.42, "look_up"), (0.6, "sit"), (1, "sit")], t),
                  pitch=-55 * ease(t, 0.46, 0.6) * (1 - ease(t, 0.8, 0.95)),
                  ground="hips_low" if 0.5 < t < 0.85 else "feet")
        shake = 0.07 * max(0.0, 1 - abs(t - 0.52) / 0.09)
        points = person(spot) + outline(rest, dims[item_id]) + [(spot[0], spot[1], 3.0)]
    elif move in ("grows", "shrinks"):
        biggest = clip(4.5 / max(w, h, 0.01), 1.6, 6.0)
        scale = lerp(1.0, biggest if move == "grows" else 0.18, ease(t, 0.15, 0.8))
        item["scale"] = scale
        back = (clip(ix + side * (w * scale / 2 + 0.7), -LIMIT, LIMIT), iy - 0.1, 0.0)
        pos = mix3(near, back, ease(t, 0.15, 0.8)) if move == "grows" else near
        pose = (pose_at([(0, "stand"), (0.3, "stand"), (0.5, "look_up"), (1, "look_up")], t) if move == "grows"
                else pose_at([(0, "stand"), (0.6, "crouch"), (1, "crouch")], t))
        who = man(pos, facing(ix - pos[0], -0.2), pose)
        points = person(pos) + outline(home, dims[item_id], scale if move == "grows" else 1.0)
        rise = 0.12 if move == "grows" else 0.3
        if t >= 1:
            item["scale"] = 1.0                  # each new shot starts at normal size
    elif move in ("multiply", "rain"):
        spread = max(w, d, 0.4)
        for k in range(14):
            cx = rng.uniform(-3.6, 3.6)
            cy = rng.uniform(-0.3, 4.0)
            if abs(cx - near[0]) < 0.6 + spread / 2 and abs(cy - near[1]) < 0.8:
                cy += 1.6
            born = 0.08 + k * 0.045
            if move == "multiply":
                size = ease(t, born, born + 0.12)
                if size > 0:
                    copies.append({"id": item_id, "pos": (cx, cy, 0.0), "rot": (0.0, 0.0, rng.uniform(-3, 3)),
                                   "scale": size})
            else:
                u = clip((t - born * 0.8) / 0.3)
                if u > 0:
                    copies.append({"id": item_id, "pos": (cx, cy, 8.0 * (1 - u * u)),
                                   "rot": (0.0, 0.0, rng.uniform(-3, 3)), "scale": 1.0})
        who = man(near, 0.3 * math.sin(s * 2.5),
                  pose_at([(0, "stand"), (0.3, "look_up"), (0.7, "look_up"), (0.85, "shrug")], t))
        points = person(near) + [(-3.0, 1.5, 0.0), (3.0, 2.5, max(h, 2.0 if move == "multiply" else 3.0))]
        rise = 0.75
    elif move == "spins":
        speed = ease(t, 0.05, 0.6)
        item["pos"] = (ix, iy, 0.5 * speed + math.sin(s * 5) * 0.08 * speed)
        item["rot"] = (math.sin(s * 3) * 0.15 * speed, 0.0, s * s * 1.6 * speed)
        pos = (clip(near[0] + side * 1.0 * ease(t, 0.2, 0.7), -LIMIT, LIMIT), near[1], 0.0)
        who = man(pos, toward, pose_at([(0, "stand"), (0.3, "stand"), (0.5, "shrug"), (1, "shrug")], t))
        points = person(pos) + outline((ix, iy, 0.5), dims[item_id])
    elif move == "flies_away":
        u = ease(t, 0.12, 1.0)
        item["pos"] = (ix + math.sin(s * 2) * 0.25 * u, iy, 9.0 * u * u)
        jump = math.sin(math.pi * clip((t - 0.35) / 0.3))
        who = man((near[0], near[1], 0.6 * jump), toward,
                  pose_at([(0, "stand"), (0.25, "crouch"), (0.45, "jump"), (0.75, "look_up")], t))
        points = person(near) + outline(home, dims[item_id]) + [(ix, iy, h + 3.0 * ease(t, 0.3, 0.9))]
        rise = 0.08
        if t >= 1:
            item["visible"] = False
    elif move == "celebrate":
        jump = abs(math.sin(s * 6))
        who = man((near[0], near[1], 0.35 * jump), 0.0, ("stand", "jump", jump))
        points = person(near, 2.3) + outline(home, dims[item_id])
    elif move == "shrug":
        who = man(near, 0.0, pose_at([(0, "stand"), (0.15, "stand"), (0.4, "shrug"), (1, "shrug")], t))
        points = person(near) + outline(home, dims[item_id])
        lens = 40.0
    elif move == "run_off":
        direction = side
        u = ease(t, 0.15, 1.0)
        pos = (near[0] + direction * 3.5 * u, near[1] + 1.2 * u, 0.0)
        who = man(pos, facing(direction, 0.35), walk=t > 0.15, walk_time=s * 2.2, pitch=10 * ease(t, 0.15, 0.3))
        points = person(near) + person(pos) + outline(home, dims[item_id])
    else:
        raise ValueError(f"unknown move {move!r}")

    camera = frame_camera(points, angle * (1 - 0.25 * t), lens, rise)
    camera["pos"] = mix3(camera["pos"], camera["target"], 0.07 * ease(t))        # slow push in
    camera["shake"] = shake
    where = who["pos"]
    after["man"] = (clip(where[0], -LIMIT, LIMIT), where[1], 0.0)

    frame = {"man": who, "items": copy.deepcopy(after["items"]), "copies": copies, "camera": camera}
    if t >= 1 and move == "flies_away":
        frame["items"][item_id]["visible"] = True
    return frame, after


def timeline_states(beats, dims):
    """The state at the start of every beat, so any frame can be rendered on its own."""
    state, states = start_state(beats, dims), []
    for n, beat in enumerate(beats):
        states.append(state)
        _, state = play(beat["action"], beat["item"], state, dims, 1.0, beat["frames"] / 24, seed=n)
    return states
