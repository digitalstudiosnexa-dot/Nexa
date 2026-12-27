"""The man: poses the skeleton made by rig.py, including a walk cycle made in code."""
import math
import re

import bpy
from mathutils import Matrix, Quaternion, Vector

HEIGHT = 1.75
SKIP = {"twist", "roll", "end", "nub", "ik", "pole", "ctrl", "target"}

# Limb directions are (forward, outward, up). "lean" bends the back, "head" is
# (nod down, turn left) in degrees. Anything left out follows the walk loop.
STAND = {
    "ua_l": (0.02, 0.16, -1), "ua_r": (0.02, 0.16, -1),
    "fa_l": (0.18, 0.08, -1), "fa_r": (0.18, 0.08, -1),
    "th_l": (0, 0.05, -1), "th_r": (0, 0.05, -1),
    "sh_l": (-0.02, 0.03, -1), "sh_r": (-0.02, 0.03, -1),
    "ft_l": (1, 0.08, -0.38), "ft_r": (1, 0.08, -0.38),
    "lean": 0, "head": (0, 0),
}


def pose(**changes):
    return {**STAND, **changes}


def both(name, value):
    return {f"{name}_l": value, f"{name}_r": value}


POSES = {
    "stand": STAND,
    "look_up": pose(head=(-38, 0)),
    "shrug": pose(**both("ua", (0.1, 0.55, -0.8)), **both("fa", (0.55, 0.75, 0.05)), head=(8, 0)),
    "crouch": pose(**both("th", (0.85, 0.08, -0.55)), **both("sh", (-0.55, 0.02, -0.85)),
                   **both("ua", (-0.55, 0.25, -0.8)), **both("fa", (-0.2, 0.2, -1)), lean=28),
    "jump": pose(**both("ua", (0.75, 0.28, 0.6)), **both("fa", (0.25, 0.02, 1)),
                 th_l=(0.25, 0.05, -1), sh_l=(-0.45, 0.02, -0.9), head=(-35, 0)),
    "reach": pose(**both("ua", (0.55, 0.14, 0.45)), **both("fa", (0.55, 0.0, 0.8)), head=(-25, 0)),
    "carry": pose(**both("ua", (0.4, 0.2, -0.9)), **both("fa", (0.95, -0.1, 0.05))),
    "sit": pose(**both("th", (1, 0.2, 0.3)), **both("sh", (0.75, 0.08, -0.66)), **both("ft", (0.45, 0.15, 0.7)),
                **both("ua", (-0.45, 0.5, -0.75)), **both("fa", (-0.1, 0.3, -1)), lean=-12),
    "perch": pose(**both("th", (1, 0.16, -0.05)), **both("sh", (0.12, 0.06, -1)),
                  **both("ua", (0.25, 0.35, -0.9)), **both("fa", (0.9, -0.05, -0.25))),
    "tie": pose(**both("ua", (0.3, 0.18, -0.95)), **both("fa", (0.55, -0.55, 0.05)),
                lean=8, head=(28, 0)),
    "dangle": pose(th_l=(0.22, 0.08, -1), th_r=(0.02, 0.08, -1),
                   sh_l=(-0.28, 0.04, -1), sh_r=(-0.4, 0.04, -1),
                   **both("ua", (0.05, 0.42, -0.9)), **both("fa", (0.25, 0.3, -0.9))),
    "blower": pose(ua_r=(0.2, 0.55, -0.8), fa_r=(0.35, 0.95, -0.05),
                   ua_l=(0.45, 0.2, -0.85), fa_l=(0.8, -0.5, 0.25),
                   th_l=(0.2, 0.08, -1), sh_l=(-0.3, 0.04, -1), sh_r=(-0.4, 0.04, -1)),
    "pop": pose(ua_r=(0.6, 0.45, 0.6), fa_r=(0.15, 0.0, 1), ua_l=(0.05, 0.4, -0.9),
                sh_l=(-0.3, 0.04, -1), sh_r=(-0.4, 0.04, -1), head=(-30, 0)),
    "wave": pose(**both("th", (1, 0.16, -0.05)), **both("sh", (0.12, 0.06, -1)),
                 ua_r=(0.15, 0.95, 0.25), fa_r=(0.05, 0.1, 1), ua_l=(0.3, 0.3, -0.9)),
}


def climb_pose(phase):
    """Hands and feet take turns going up the ladder. phase: any number of turns."""
    s = math.sin(phase * math.tau)
    left, right = max(0.0, s), max(0.0, -s)
    return pose(
        ua_l=(0.85, 0.2, -0.15 + 0.55 * left), fa_l=(0.55, -0.05, 0.75),
        ua_r=(0.85, 0.2, -0.15 + 0.55 * right), fa_r=(0.55, -0.05, 0.75),
        th_l=(0.25 + 0.6 * left, 0.08, -1), th_r=(0.25 + 0.6 * right, 0.08, -1),
        sh_l=(-0.15 - 0.3 * left, 0.02, -1), sh_r=(-0.15 - 0.3 * right, 0.02, -1),
        lean=10, head=(-15, 0))


def walk_pose(seconds):
    """One step with each leg every 1.15 s."""
    phase = seconds / 1.15 * math.tau
    changes = {}
    for side, offset in (("l", 0.0), ("r", math.pi)):
        swing = 0.42 * math.sin(phase + offset)
        knee = swing - 0.95 * max(0.0, math.cos(phase + offset)) ** 2
        arm = -0.38 * math.sin(phase + offset)
        changes[f"th_{side}"] = (math.sin(swing), 0.04, -math.cos(swing))
        changes[f"sh_{side}"] = (math.sin(knee), 0.03, -math.cos(knee))
        changes[f"ua_{side}"] = (math.sin(arm), 0.15, -math.cos(arm))
        changes[f"fa_{side}"] = (math.sin(arm + 0.35), 0.08, -math.cos(arm + 0.35))
    return pose(lean=4, **changes)


def flail_pose(phase):
    a = phase * math.tau
    arm = lambda s: (0.35 * math.cos(a + s), 0.8, 0.5 * math.sin(a + s))
    return pose(ua_l=arm(0), fa_l=arm(0.9), ua_r=arm(2.4), fa_r=arm(3.3),
                th_l=(0.6 + 0.3 * math.sin(a), 0.2, -0.6), th_r=(0.6 - 0.3 * math.sin(a), 0.2, -0.6),
                sh_l=(0.1, 0.1, -1), sh_r=(0.1, 0.1, -1), head=(20, 0))


def mix(a, b, w):
    """Blend two poses."""
    out = {}
    for k in set(a) | set(b):
        if k not in a or k not in b:
            continue
        x, y = a[k], b[k]
        if isinstance(x, (int, float)):
            out[k] = x + (y - x) * w
        else:
            out[k] = tuple(i + (j - i) * w for i, j in zip(x, y))
    return out


def bone_words(name):
    name = re.sub(r"^.*:", "", name)
    name = re.sub(r"([a-z])([A-Z])", r"\1 \2", name)
    return [w for w in re.split(r"[^a-z]+", name.lower()) if w]


def find_bones(bones):
    """Map roles such as 'th_l' to bone names."""
    def depth(b):
        return len(b.parent_recursive)

    tests = {
        "hips": lambda k: "hip" in k or "pelvis" in k,
        "spine": lambda k: "spine" in k,
        "neck": lambda k: "neck" in k,
        "head": lambda k: "head" in k,
        "th": lambda k: any(x in k for x in ("upperleg", "upleg", "thigh")),
        "sh": lambda k: any(x in k for x in ("lowerleg", "calf", "shin"))
        or (k.endswith("leg") and not any(x in k for x in ("upperleg", "upleg"))),
        "foot": lambda k: "foot" in k or "ankle" in k,
        "toe": lambda k: "toe" in k or k.endswith("ball"),
        "ua": lambda k: "upperarm" in k or "uparm" in k
        or (k.endswith("arm") and not any(x in k for x in ("fore", "lower", "armature"))),
        "fa": lambda k: k == "fore" or "forearm" in k or "lowerarm" in k,
        "hand": lambda k: k.endswith("hand"),
    }
    found = {}
    for b in sorted(bones, key=lambda b: (depth(b), len(b.name))):
        words = bone_words(b.name)
        if SKIP & set(words):
            continue
        side = "l" if {"l", "left"} & set(words) else "r" if {"r", "right"} & set(words) else ""
        key = "".join(w for w in words if w not in ("l", "r", "left", "right"))
        for role, test in tests.items():
            sided = role in ("th", "sh", "foot", "toe", "ua", "fa", "hand")
            if sided != bool(side) or not test(key):
                continue
            found.setdefault(f"{role}_{side}" if sided else role, b.name)
    need = ["hips", "spine", "head"] + [f"{r}_{s}" for r in ("th", "sh", "foot", "ua", "fa") for s in "lr"]
    missing = [r for r in need if r not in found]
    if missing:
        names = ", ".join(b.name for b in bones)
        raise SystemExit(f"Bones not found: {missing}\nBone names in the model: {names}")
    return found


class Actor:
    def __init__(self, objects):
        """objects: the skeleton and the mesh it moves."""
        scene = bpy.context.scene
        arms = [o for o in objects if o.type == "ARMATURE"]
        if not arms:
            raise SystemExit("The character file has no skeleton.")
        self.arm = arms[0]
        self.meshes = [o for o in objects if o.type == "MESH" and
                       any(m.type == "ARMATURE" for m in o.modifiers)]
        for o in objects:
            if o.type == "MESH" and o not in self.meshes:
                o.hide_render = o.hide_viewport = True      # helper shapes

        bones = self.arm.data.bones
        self.order = []

        def walk_tree(b):
            self.order.append(b.name)
            for c in b.children:
                walk_tree(c)

        for b in bones:
            if b.parent is None:
                walk_tree(b)
        self.parent = {b.name: b.parent.name if b.parent else None for b in bones}
        self.rest = {b.name: b.matrix_local.copy() for b in bones}
        self.offset = {n: self.rest[p].inverted() @ self.rest[n] if p else self.rest[n]
                       for n, p in self.parent.items()}
        self.role = find_bones(bones)
        self.samples = [{}]

        # root (where he stands, which way he faces) > tilt (falling) > shift > model
        def empty(name, parent=None):
            e = bpy.data.objects.new(name, None)
            scene.collection.objects.link(e)
            e.parent = parent
            return e

        self.root = empty("man_root")
        self.tilt = empty("man_tilt", self.root)
        self.shift = empty("man_shift", self.tilt)
        self.model = empty("man_model", self.shift)
        for o in objects:
            if o.animation_data:
                o.animation_data_clear()
            if o.parent is None or o.parent not in objects:
                world = o.matrix_world.copy()
                o.parent = self.model
                o.matrix_world = world
        self._normalise()

    # ---------- setup ----------
    def _bounds(self):
        dg = bpy.context.evaluated_depsgraph_get()
        lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
        for o in self.meshes:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            for v in me.vertices:
                w = ev.matrix_world @ v.co
                for i in range(3):
                    lo[i], hi[i] = min(lo[i], w[i]), max(hi[i], w[i])
            ev.to_mesh_clear()
        return lo, hi

    def _head(self, matrices, role):
        """World position of a bone, before any root movement."""
        return self.base @ matrices[self.role[role]].translation

    def _normalise(self):
        """Make him 1.75 m tall, feet on the ground, hips at 0,0, facing -Y."""
        view = bpy.context.view_layer
        self.arm.data.pose_position = "REST"
        view.update()
        lo, hi = self._bounds()
        scale = HEIGHT / max(hi.z - lo.z, 1e-6)
        mw = self.arm.matrix_world.copy()
        left = (mw @ self.rest[self.role["ua_l"]].translation) - (mw @ self.rest[self.role["ua_r"]].translation)
        forward = left.cross(Vector((0, 0, 1)))
        yaw = math.atan2(-1, 0) - math.atan2(forward.y, forward.x)
        hips = mw @ self.rest[self.role["hips"]].translation
        self.model.matrix_world = (Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(scale, 4)
                                   @ Matrix.Translation((-hips.x, -hips.y, -lo.z)))
        view.update()
        self.base = self.arm.matrix_world.copy()         # armature -> metres
        self.arm.data.pose_position = "POSE"

        inv = self.base.to_3x3().normalized().inverted()
        self.U = (inv @ Vector((0, 0, 1))).normalized()
        self.F = (inv @ Vector((0, -1, 0))).normalized()
        self.L = (inv @ Vector((1, 0, 0))).normalized()

        rest = self._solve({}, {}, {})[0]
        self.hip_height = self._head(rest, "hips").z
        self.feet = [r for r in ("foot_l", "foot_r", "toe_l", "toe_r") if r in self.role]
        ankle = min(self._head(rest, r).z for r in ("foot_l", "foot_r"))
        self.feet = ["foot_l", "foot_r"]
        self.sole = ankle                      # his model is mid-step: use the lower ankle
        self.speed = 1.2

    # ---------- posing ----------
    def _solve(self, basis, aims, turns):
        matrices, out = {}, {}
        for n in self.order:
            p = self.parent[n]
            inherit = matrices[p] @ self.offset[n] if p else self.offset[n]
            m = inherit @ basis[n] if n in basis else inherit.copy()
            if n in aims or n in turns:
                head = m.translation.copy()
                rotations = []
                if n in aims:
                    local_tip, target, weight = aims[n]
                    tip = m @ local_tip
                    q = (tip - head).rotation_difference(target)
                    rotations.append(Quaternion().slerp(q, weight))
                rotations += turns.get(n, [])
                for q in rotations:
                    m = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ m
            matrices[n] = m
            out[n] = inherit.inverted() @ m
        return matrices, out

    def apply(self, pos, yaw=0.0, target=None, walk=0.0, walk_time=0.0, weight=1.0,
              pitch=0.0, roll=0.0, ground="feet"):
        """pos: where he is (z = height of the floor under him, or his soles).
        ground: "feet" keeps his feet on pos.z, "seat" puts his backside there,
        "hips" puts his hips at pos.z (flying, falling)."""
        if walk > 0:
            step = walk_pose(walk_time)
            target = step if target is None else mix(step, target, weight)
            weight = 1.0
        aims, turns = {}, {}
        if target and weight > 0:
            chain = {"ua": "fa", "fa": "hand", "th": "sh", "sh": "foot", "ft": "toe"}
            for key, value in target.items():
                if key in ("lean", "head"):
                    continue
                part, side = key.split("_")
                bone = self.role["foot_" + side if part == "ft" else f"{part}_{side}"]
                child = self.role.get(f"{chain[part]}_{side}")
                if child:
                    local_tip = self.rest[bone].inverted() @ self.rest[child].translation
                else:
                    local_tip = Vector((0, self.arm.data.bones[bone].length, 0))
                f, o, u = value
                direction = self.F * f + self.L * (o if side == "l" else -o) + self.U * u
                aims[bone] = (local_tip, direction.normalized(), weight)
            if target.get("lean"):
                turns[self.role["spine"]] = [Quaternion(self.L, math.radians(target["lean"] * weight))]
            nod, turn = target.get("head", (0, 0))
            if nod or turn:
                turns[self.role["head"]] = [Quaternion(self.L, math.radians(nod * weight)),
                                            Quaternion(self.U, math.radians(turn * weight))]
        matrices, out = self._solve({}, aims, turns)
        for pb in self.arm.pose.bones:
            pb.matrix_basis = out[pb.name]

        hips = self._head(matrices, "hips")
        if ground == "feet":
            lift = -min(self._head(matrices, r).z - self.sole for r in self.feet)
        elif ground == "seat":
            lift = 0.14 - hips.z
        else:
            lift = -hips.z
        shift = Matrix.Translation((-hips.x, -hips.y, lift))
        root = Matrix.Translation(pos) @ Matrix.Rotation(yaw, 4, "Z")
        pivot = hips.z + lift
        tilt = (Matrix.Translation((0, 0, pivot)) @ Matrix.Rotation(math.radians(pitch), 4, "X")
                @ Matrix.Rotation(math.radians(roll), 4, "Y") @ Matrix.Translation((0, 0, -pivot)))
        self.root.matrix_basis, self.tilt.matrix_basis, self.shift.matrix_basis = root, tilt, shift
        self.world = root @ tilt @ shift @ self.base
        self.matrices = matrices

    def point(self, role):
        """World position of a body part in the current pose."""
        if role not in self.role:
            role = role.replace("hand", "fa")
        return self.world @ self.matrices[self.role[role]].translation
