"""Builds the 3D world and renders the frames listed in plan.json.

python scene_assets.py --shard 0 --shards 16             one slice of the video, into frames/
python scene_assets.py --stills --shard 0 --shards 3     one test picture per story line, into stills/
"""
import argparse
import glob
import json
import math
import os
import random
import tempfile
import time
import zipfile

import bpy  # must come before bmesh
import bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import actor
import rig
from actor import POSES, climb_pose, flail_pose, mix

V = Vector
FPS = 24
ASSETS = os.environ.get("ASSETS", "assets")

TREE = V((0.0, 3.0, 0.0))
SPOT = V((0.45, 0.55, 0.0))          # where he stands under the item
AWAY = math.pi                       # facing the tree (his back to the camera)
FRONT = 0.0                          # facing the camera
STILL_AT = {"jump_and_miss": 0.36, "fetch_ladder": 0.88, "chair_tips": 0.5, "tie_one_balloon": 0.85,
            "shoot_past": 0.55, "pop_balloons": 0.55, "land_on_tree": 0.85, "both_stuck": 0.95,
            "tie_many_balloons": 0.75, "ladder_too_short": 0.8}


def clip(x):
    return min(1.0, max(0.0, x))


def ease(t, a=0.0, b=1.0):
    x = clip((t - a) / (b - a))
    return x * x * (3 - 2 * x)


def lerp(a, b, w):
    return a + (b - a) * w


def timeline(keys, t):
    """keys: [(time, pose), ...]"""
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            return mix(a, b, ease(t, t0, t1))
    return keys[-1][1]


def facing(direction):
    return math.atan2(direction.x, -direction.y)


# ------------------------------------------------------------------ helpers
def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def empty(name, parent=None):
    e = link(bpy.data.objects.new(name, None))
    e.parent = parent
    return e


def import_glb(pattern):
    paths = sorted(glob.glob(os.path.join(ASSETS, pattern)))
    if not paths:
        raise SystemExit(f"Missing file: {ASSETS}/{pattern}")
    return import_glb_file(paths[0])


def import_glb_file(path):
    if not os.path.isfile(path):
        raise SystemExit(f"Missing file: {path}")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    return new


def verts(mesh_objects):
    out = []
    for o in mesh_objects:
        co = np.empty(len(o.data.vertices) * 3, dtype=np.float32)
        o.data.vertices.foreach_get("co", co)
        m = np.array(o.matrix_world)
        out.append(co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
    return np.concatenate(out)


def flatten(objs):
    """Turn an imported model into plain meshes at the same world place."""
    meshes = []
    for o in objs:
        if o.type != "MESH":
            continue
        if o.data.shape_keys:
            o.shape_key_clear()
        data = o.data.copy()
        data.transform(o.matrix_world)
        meshes.append(link(bpy.data.objects.new(o.name + "_p", data)))
    for o in objs:
        bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    return meshes


def normalise(meshes, height, anchor=None, turn=0.0, widen=1.0):
    """Scale to a height and move so the bottom centre sits at 0,0,0."""
    p = verts(meshes)
    lo, hi = p.min(0), p.max(0)
    s = height / (hi[2] - lo[2])
    c = (lo + hi) / 2 if anchor is None else anchor
    base = c[2] if anchor is not None else lo[2]
    m = (Matrix.Rotation(turn, 4, "Z") @ Matrix.Diagonal((s * widen, s * widen, s, 1))
         @ Matrix.Translation((-float(c[0]), -float(c[1]), -float(base))))
    for o in meshes:
        o.data.transform(m)
        o.data.update()
    return meshes


def fit_centered(meshes, size):
    """Center an arbitrary model and fit its longest dimension to size."""
    points = verts(meshes)
    center = (points.min(0) + points.max(0)) / 2
    extent = points.max(0) - points.min(0)
    longest = float(extent.max())
    if longest <= 1e-6:
        raise SystemExit("Story item has no usable model dimensions.")
    transform = Matrix.Scale(size / longest, 4) @ Matrix.Translation(-Vector(center))
    for obj in meshes:
        obj.data.transform(transform)
        obj.data.update()
    return meshes


def prop(meshes, name):
    root = empty(name)
    for o in meshes:
        o.parent = root
    return root


def collection(meshes, name):
    """Hidden library entry, drawn many times with instance()."""
    col = bpy.data.collections.new(name)
    for o in meshes:
        bpy.context.scene.collection.objects.unlink(o)
        col.objects.link(o)
    return col


def instance(col, loc, turn=0.0, scale=1.0):
    e = empty("i")
    e.instance_type, e.instance_collection = "COLLECTION", col
    e.location, e.rotation_euler.z, e.scale = loc, turn, (scale,) * 3
    return e


def show(thing, visible):
    for o in [thing, *thing.children_recursive]:
        o.hide_render = o.hide_viewport = not visible


def material(name, color, rough=0.6, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def mesh_object(name, points, faces, mat, smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(points, [], faces)
    if smooth:
        data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
    data.materials.append(mat)
    return link(bpy.data.objects.new(name, data))


def tube(name, a, b, r1, r2, mat, sides=14):
    a, b = V(a), V(b)
    q = (b - a).to_track_quat("Z", "Y")
    ring = [q @ V((math.cos(i / sides * math.tau), math.sin(i / sides * math.tau), 0)) for i in range(sides)]
    pts = [a + p * r1 for p in ring] + [b + p * r2 for p in ring]
    faces = [(i, (i + 1) % sides, (i + 1) % sides + sides, i + sides) for i in range(sides)]
    faces += [tuple(range(sides - 1, -1, -1)), tuple(range(sides, 2 * sides))]
    return mesh_object(name, pts, faces, mat)


def lines_object(name, mat, radius):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", radius, 0
    c.materials.append(mat)
    return link(bpy.data.objects.new(name, c))


def set_lines(o, lines):
    o.data.splines.clear()
    for pts in lines:
        s = o.data.splines.new("POLY")
        s.points.add(len(pts) - 1)
        for p, co in zip(s.points, pts):
            p.co = (*co, 1)


# ------------------------------------------------------------------ the world
def build_sky():
    objs = import_glb("free_-_skybox_basic_sky.glb")
    image = next(n.image for o in objs if o.type == "MESH" for s in o.material_slots
                 for n in s.material.node_tree.nodes if n.type == "TEX_IMAGE")
    for o in objs:
        bpy.data.objects.remove(o)
    world = bpy.data.worlds.new("sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1, 1, -1)       # the picture is stored upside down
    mapping.inputs["Rotation"].default_value = (0, 0, 1.83)  # puts its sun front-left
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = image
    split, join = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeCombineXYZ")
    floor = nt.nodes.new("ShaderNodeMath")
    floor.operation = "MAXIMUM"
    floor.inputs[1].default_value = 0.045
    nt.links.new(coord.outputs["Generated"], split.inputs["Vector"])
    nt.links.new(split.outputs["X"], join.inputs["X"])
    nt.links.new(split.outputs["Y"], join.inputs["Y"])
    nt.links.new(split.outputs["Z"], floor.inputs[0])
    nt.links.new(floor.outputs[0], join.inputs["Z"])
    nt.links.new(join.outputs["Vector"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    bg = nt.nodes["Background"]
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.9

    sun = link(bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")))
    sun.data.energy, sun.data.color, sun.data.angle = 3.6, (1.0, 0.92, 0.8), math.radians(1.5)
    sun.rotation_euler = V((-0.45, -0.65, 0.6)).to_track_quat("Z", "Y").to_euler()


def build_ground():
    folder = tempfile.mkdtemp()
    with zipfile.ZipFile(os.path.join(ASSETS, "Grass004_1K-JPG.zip")) as z:
        z.extractall(folder)
    m = material("grass", (0.1, 0.25, 0.03), 0.9)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Specular IOR Level"].default_value = 0.2
    uv = nt.nodes.new("ShaderNodeTexCoord")
    scale = nt.nodes.new("ShaderNodeMapping")
    scale.inputs["Scale"].default_value = (1500, 1500, 1)
    nt.links.new(uv.outputs["UV"], scale.inputs["Vector"])

    def tex(kind, data=False):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(os.path.join(folder, f"Grass004_1K-JPG_{kind}.jpg"))
        if data:
            n.image.colorspace_settings.name = "Non-Color"
        nt.links.new(scale.outputs["Vector"], n.inputs["Vector"])
        return n

    noise = nt.nodes.new("ShaderNodeTexNoise")        # big patches, so the tiles don't show
    noise.inputs["Scale"].default_value = 0.09
    nt.links.new(uv.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.35, (0.55, 0.65, 0.45, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.68, (1.35, 1.25, 0.9, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    mult = nt.nodes.new("ShaderNodeMix")
    mult.data_type, mult.blend_type = "RGBA", "MULTIPLY"
    mult.inputs["Factor"].default_value = 1.0
    nt.links.new(tex("Color").outputs["Color"], mult.inputs[6])
    nt.links.new(ramp.outputs["Color"], mult.inputs[7])
    nt.links.new(mult.outputs[2], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeNormalMap")
    bump.inputs["Strength"].default_value = 0.8
    nt.links.new(tex("NormalGL", True).outputs["Color"], bump.inputs["Color"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bpy.ops.mesh.primitive_plane_add(size=3000)
    bpy.context.object.data.materials.append(m)


def build_tufts():
    """Real blades of grass close to the action."""
    rng = random.Random(3)
    pts, faces = [], []
    for i in range(26):
        x, y, a = rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), rng.uniform(0, math.tau)
        h, w = rng.uniform(0.04, 0.11), 0.006
        dx, dy = math.cos(a) * w, math.sin(a) * w
        lean = V((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), 0))
        pts += [(x - dx, y - dy, 0), (x + dx, y + dy, 0), (x + lean.x, y + lean.y, h)]
        faces.append((i * 3, i * 3 + 1, i * 3 + 2))
    blade = mesh_object("tuft", pts, faces, material("blade", (0.09, 0.2, 0.025), 0.7))
    bpy.context.scene.collection.objects.unlink(blade)
    for _ in range(1700):
        p = V((rng.uniform(-6.5, 6), rng.uniform(-5.5, 5.5), 0))
        if (p - TREE).length < 0.6:
            continue
        o = link(bpy.data.objects.new("t", blade.data))
        o.location, o.rotation_euler.z, o.scale = p, rng.uniform(0, 6.28), (rng.uniform(0.6, 1.3),) * 3


def tree_variants():
    """The tree file holds three trees side by side: split them."""
    objs = import_glb("tree_animate.glb")
    bpy.context.scene.frame_set(1)
    meshes = flatten(objs)
    cuts = [-1e9, -115.0, -35.0, 1e9]
    trees = []
    for k in range(3):
        parts = []
        for o in meshes:
            data = o.data.copy()
            bm = bmesh.new()
            bm.from_mesh(data)
            gone = [f for f in bm.faces if not cuts[k] <= f.calc_center_median().x < cuts[k + 1]]
            bmesh.ops.delete(bm, geom=gone, context="FACES")
            bm.to_mesh(data)
            bm.free()
            if len(data.polygons):
                parts.append(link(bpy.data.objects.new(f"tree{k}", data)))
        bark = [o for o in parts if "bark" in o.data.materials[0].name.lower()]
        p = verts(bark or parts)
        trunk = p[p[:, 2] < p[:, 2].min() + 0.04 * (p[:, 2].max() - p[:, 2].min())]
        base = np.array([trunk[:, 0].mean(), trunk[:, 1].mean(), p[:, 2].min()])
        trees.append(normalise(parts, 8.6, anchor=base))
    for o in meshes:
        bpy.data.objects.remove(o)
    return trees


def car_variants():
    objs = import_glb("generic_passenger_car_pack*.glb")
    disk = [o for o in objs if o.type == "MESH" and o.name.startswith("Cylinder001")]
    meshes = flatten([o for o in objs if o not in disk])
    for o in disk:
        bpy.data.objects.remove(o)
    centre = lambda o: (verts([o]).min(0) + verts([o]).max(0)) / 2
    wheels = [o for o in meshes if o.name.startswith("Wheel")]
    groups = {}
    for o in meshes:
        if not o.name.startswith("Wheel"):
            groups.setdefault(o.name.rsplit("_", 3)[0], []).append(o)
    centres = {k: (verts(g).min(0) + verts(g).max(0)) / 2 for k, g in groups.items()}
    for w in wheels:
        c = centre(w)
        best = min(centres, key=lambda k: np.linalg.norm(centres[k][:2] - c[:2]))
        groups[best].append(w)
    cars = []
    for name, group in groups.items():
        body = verts([o for o in group if not o.name.startswith("Wheel")])
        xy = body[:, :2] - body[:, :2].mean(0)
        axis = np.linalg.eigh(np.cov(xy.T))[1][:, 1]                  # length direction
        turn = math.pi / 2 - math.atan2(axis[1], axis[0])
        p = verts(group)
        cars.append(collection(normalise(group, float(p[:, 2].max() - p[:, 2].min()) * 1.1,
                                         turn=turn), f"car_{name}"))
    return cars


def build_town(house, trees, cars):
    rng = random.Random(11)
    asphalt = material("asphalt", (0.025, 0.026, 0.03), 0.85)
    paint = material("paint", (0.6, 0.55, 0.25), 0.7)

    def slab(x0, x1, y0, y1, z, mat):
        mesh_object("road", [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat)

    rows, cols = [17, 47, 77, 107, -33], [-62, -31, 31, 62]
    for y in rows:
        slab(-110, 110, y - 3, y + 3, 0.02, asphalt)
        for x in range(-108, 108, 6):
            slab(x, x + 3, y - 0.08, y + 0.08, 0.03, paint)
    for x in cols:
        slab(x - 3, x + 3, -60, 130, 0.015, asphalt)
    for x in range(-92, 96, 13):
        for y in range(-52, 126, 15):
            p = V((x + rng.uniform(-1.5, 1.5), y + rng.uniform(-1, 1), 0))
            near_road = any(abs(p.y - r) < 8 for r in rows) or any(abs(p.x - c) < 8 for c in cols)
            if near_road or (-24 < p.x < 20 and -26 < p.y < 14):
                continue
            instance(house, p, rng.randrange(4) * math.pi / 2, rng.uniform(0.75, 1.0))
    for _ in range(90):
        p = V((rng.uniform(-90, 90), rng.uniform(-50, 125), 0))
        if any(abs(p.y - r) < 5 for r in rows) or any(abs(p.x - c) < 5 for c in cols):
            continue
        if -16 < p.x < 16 and -22 < p.y < 14:
            continue
        instance(rng.choice(trees), p, rng.uniform(0, 6.28), rng.uniform(0.55, 0.9))
    for y in rows:
        for x in range(-95, 100, 17):
            if rng.random() < 0.6 and not any(abs(x - c) < 6 for c in cols):
                instance(rng.choice(cars), V((x, y + rng.choice((-1.5, 1.5)), 0.02)), math.pi / 2)


def blower_model(name):
    """A plain, unbranded leaf blower. Origin at the grip, nozzle along +X."""
    orange = material("blower_orange", (0.85, 0.22, 0.01), 0.35)
    black = material("blower_black", (0.015, 0.015, 0.018), 0.45)
    parts = [tube(name, (-0.2, 0, -0.12), (0.12, 0, -0.12), 0.1, 0.1, orange),
             tube(name, (-0.26, 0, -0.12), (-0.2, 0, -0.12), 0.075, 0.1, black),
             tube(name, (0.12, 0, -0.12), (0.34, 0, -0.13), 0.075, 0.055, orange),
             tube(name, (0.34, 0, -0.13), (0.82, 0, -0.16), 0.052, 0.038, black),
             tube(name, (-0.09, 0, -0.04), (-0.07, 0, 0.01), 0.022, 0.022, black),
             tube(name, (0.09, 0, -0.04), (0.07, 0, 0.01), 0.022, 0.022, black),
             tube(name, (-0.09, 0, 0.0), (0.09, 0, 0.0), 0.024, 0.024, black),
             tube(name, (-0.19, 0, -0.25), (0.0, 0, -0.25), 0.055, 0.055, black)]
    return prop(parts, name)


def procedural_chair(name, height):
    root = empty(name)
    wood = material(name + "_wood", (0.42, 0.2, 0.07), 0.75)
    w, d, leg = height * 0.82, height * 0.76, height * 0.46
    box((0, 0, leg), (w, d, height * 0.08), wood, root)
    box((0, d * 0.42, leg + height * 0.25), (w, height * 0.07, height * 0.5), wood, root)
    for x in (-w * 0.42, w * 0.42):
        for y in (-d * 0.4, d * 0.4):
            box((x, y, leg * 0.5), (height * 0.07, height * 0.07, leg), wood, root)
    return root


def procedural_kite(name, height):
    root = empty(name)
    w, h = height * 0.38, height * 0.5
    blue, yellow = material(name + "_blue", (0.03, 0.25, 0.85)), material(name + "_yellow", (0.98, 0.72, 0.04))
    points = [(0, 0, h), (w, 0, 0), (0, 0, -h), (-w, 0, 0)]
    mesh_object(name + "_upper", points, [(0, 1, 2)], blue).parent = root
    mesh_object(name + "_lower", points, [(0, 2, 3)], yellow).parent = root
    frame = material(name + "_frame", (0.22, 0.12, 0.04))
    for a, b in zip(points, points[1:] + points[:1]):
        tube(name + "_edge", a, b, height * 0.012, height * 0.012, frame).parent = root
    tube(name + "_spine", points[0], points[2], height * 0.009, height * 0.009, frame).parent = root
    tube(name + "_crossbar", points[3], points[1], height * 0.009, height * 0.009, frame).parent = root
    return root


def procedural_item(name, fallback, height):
    if fallback == "kite":
        return procedural_kite(name, height)
    if fallback == "chair":
        return procedural_chair(name, height)
    if fallback == "leaf_blower":
        root = empty(name)
        blower_model(name + "_blower").parent = root
        return root
    if fallback == "balloon":
        root = empty(name)
        colors = material(name + "_balloon", (0.82, 0.03, 0.08), 0.2)
        o = link(bpy.data.objects.new(name + "_mesh", balloon_mesh(colors)))
        o.parent, o.scale = root, (height / 0.44,) * 3
        return root
    if fallback == "generic_prop":
        root = empty(name)
        body = material(name + "_placeholder", (0.12, 0.42, 0.78), 0.55)
        box((0, 0, 0), (height * 0.72, height * 0.62, height), body, root)
        ball((0, -height * 0.34, 0), height * 0.2, body, root, 1.2)
        return root
    raise SystemExit(f"Unsupported procedural fallback {fallback!r} for {name!r}")


def balloon_mesh(mat):
    seg, ring = 18, 12
    pts, faces = [], []
    for j in range(ring + 1):
        a = math.pi * j / ring
        for i in range(seg):
            b = math.tau * i / seg
            r = 0.17 * math.sin(a) * (1 - 0.12 * (j / ring) ** 3)
            pts.append((r * math.cos(b), r * math.sin(b), 0.205 * math.cos(a)))
    for j in range(ring):
        for i in range(seg):
            a, b = j * seg + i, j * seg + (i + 1) % seg
            faces.append((a, a + seg, b + seg, b))
    n = len(pts)
    pts += [(0.025 * math.cos(i), 0.025 * math.sin(i), -0.235) for i in (0, 2.09, 4.19)] + [(0, 0, -0.2)]
    faces += [(n, n + 1, n + 3), (n + 1, n + 2, n + 3), (n + 2, n, n + 3)]
    data = bpy.data.meshes.new("balloon")
    data.from_pydata(pts, [], faces)
    data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
    data.materials.append(mat)
    return data


def cluster_offsets(count=101):
    """Balloon places relative to his belt."""
    rng = random.Random(5)
    spots = [V((0.16, -0.05, 1.55))]
    gap, tries = 0.31, 0
    while len(spots) < count:
        x, y, z = (rng.uniform(-1, 1) for _ in range(3))
        tries += 1
        if x * x + y * y + z * z > 1:
            continue
        p = V((x * 1.05, y * 0.9, 2.25 + z * 0.95))
        if all((p - q).length > gap for q in spots):
            spots.append(p)
        elif tries > 3000:
            gap, tries = gap * 0.95, 0
    return spots


def load_man():
    new = os.path.join(ASSETS, "new_man.glb")        # an uploaded, already rigged character
    if os.path.isfile(new):
        objs = import_glb_file(new)
        if not any(o.type == "ARMATURE" for o in objs):
            raise SystemExit("assets/new_man.glb has no skeleton. Upload a rigged character.")
        return actor.Actor(objs)
    path = glob.glob(os.path.join(ASSETS, "man_in_white*.glb"))
    if not path:
        raise SystemExit(f"Missing file: {ASSETS}/man_in_white_t-shirt_and_jeans_walking.glb")
    arm = rig.load_man(path[0])
    bpy.context.view_layer.update()
    return actor.Actor([arm, *arm.children])


# ------------------------------------------------------------------ the show
class Show:
    def __init__(self, plan):
        self.plan = plan
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = self.scene = bpy.context.scene
        sc.render.fps = FPS
        build_sky()
        build_ground()
        build_tufts()
        self.man = load_man()

        house = collection(normalise(flatten(import_glb("farm_house.glb")), 8.0), "house")
        instance(house, V((-9.5, 8.5, 0)), 0.0)
        trees = tree_variants()
        self.tree = prop([o for o in trees[1]], "home_tree")
        self.tree.location = TREE
        copies = []
        for i, meshes in enumerate(trees):
            clones = [link(bpy.data.objects.new(f"lib{i}", o.data)) for o in meshes]
            copies.append(collection(clones, f"tree{i}"))
        for o in trees[0] + trees[2]:
            bpy.data.objects.remove(o)
        instance(copies[0], V((9.5, 9.0, 0)), 1.0, 0.85)
        instance(copies[2], V((-3.5, 13.0, 0)), 2.0, 0.9)

        fence = collection(normalise(flatten(import_glb("wooden_fence.glb")), 1.25), "fence")
        for k in range(9):
            instance(fence, V((-3.4 + k * 2.45, 10.2, 0)), math.pi / 2)
        for k in range(3):
            instance(fence, V((-4.75, -0.9 + k * 2.45, 0)), 0.0)

        self.cars = car_variants()
        build_town(house, copies, self.cars)

        self.build_cast()
        self.camera = link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam")))
        self.camera.data.sensor_fit, self.camera.data.sensor_height = "VERTICAL", 36
        sc.camera = self.camera
        self.render_settings()

    def build_cast(self):
        """Props for the tree story. free_scene.FreeShow replaces this."""
        plan = self.plan
        # the item stuck in the tree
        bpy.context.view_layer.update()
        leaves = verts(list(self.tree.children))
        near = leaves[(np.abs(leaves[:, 0] - 0.55) < 0.7) & (np.abs(leaves[:, 2] - 5.6) < 0.7)]
        front = float(near[:, 1].min()) if len(near) else 0.8
        self.item_at = V((0.55, min(max(front + 0.15, -0.2), 2.2), 5.6))
        self.item_name = plan.get("item", "kite")
        self.item_rotation = tuple(math.radians(v) for v in plan.get(
            "item_rotation_degrees", (7, -29, -37) if self.item_name == "kite" else (0, 0, 0)))
        self.item_tether = plan.get("item_tether", self.item_name in ("kite", "balloon"))
        self.item = self.make_item(
            self.item_name, plan.get("item_file"), plan.get("item_fallback", self.item_name),
            plan.get("item_height", 1.8))

        chair_path = os.path.join(ASSETS, "chair.glb")
        if os.path.isfile(chair_path):
            chair = normalise(flatten(import_glb_file(chair_path)), 1.0)
            self.seat = self.seat_height(chair)
            self.chair = prop(chair, "chair")
        else:
            self.seat = 0.47
            self.chair = procedural_chair("chair", 1.0)
        self.ladder = prop(normalise(flatten(import_glb("ladder_metallic_tool.glb")), 1.6, widen=1.4), "ladder")
        self.blower = blower_model("blower")

        colors = [(0.75, 0.01, 0.015), (0.01, 0.12, 0.75), (0.95, 0.55, 0.0), (0.01, 0.4, 0.07),
                  (0.75, 0.02, 0.35)]
        meshes = [balloon_mesh(material(f"b{i}", c, 0.12)) for i, c in enumerate(colors)]
        self.spots = cluster_offsets()
        self.balloons = [link(bpy.data.objects.new("bal", meshes[i % 5])) for i in range(len(self.spots))]
        self.strings = lines_object("strings", material("string", (0.75, 0.75, 0.75), 0.5), 0.0035)
        self.shards = []
        for i in range(30):
            o = mesh_object("shard", [(0, 0, 0.05), (0.035, 0, -0.02), (-0.03, 0.01, -0.02)], [(0, 1, 2)],
                            material(f"s{i}", colors[i % 5], 0.3, emit=0.2))
            self.shards.append(o)
        self.air = lines_object("air", material("air", (0.9, 0.93, 1.0), 0.4, emit=0.6), 0.006)

    def make_item(self, name, filename, fallback, height):
        path = os.path.join(ASSETS, filename) if filename else None
        if path and os.path.isfile(path) and os.path.getsize(path) > 0:
            meshes = flatten(import_glb_file(path))
            if fallback == "kite":
                for o in list(meshes):
                    if o.data.materials and o.data.materials[0].name.startswith("string"):
                        meshes.remove(o)
                        bpy.data.objects.remove(o)
            if not meshes:
                raise SystemExit(f"Story item has no usable meshes: {path}")
            fit_centered(meshes, height)
            root = prop(meshes, name)
        else:
            root = procedural_item(name, fallback, height)
        self.item_string = lines_object("item_string", material("istr", (0.8, 0.8, 0.8), 0.5), 0.006)
        return root

    @staticmethod
    def seat_height(meshes):
        heights, areas = [], []
        for o in meshes:
            for poly in o.data.polygons:
                if poly.normal.z > 0.9 and 0.3 < poly.center.z < 0.7:
                    heights.append(poly.center.z)
                    areas.append(poly.area)
        return float(np.average(heights, weights=areas)) if areas else 0.47

    def render_settings(self):
        sc = self.scene
        sc.render.engine = "CYCLES"
        c = sc.cycles
        c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = "CPU", 12, True, 0.1
        c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 5, 2, 2, 12
        c.transmission_bounces, c.caustics_reflective, c.caustics_refractive = 2, False, False
        sc.render.resolution_x, sc.render.resolution_y = 540, 960
        sc.render.use_persistent_data = True
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 93
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
        sc.view_settings.exposure = 0.45

    # ---------- small tools ----------
    def look(self, pos, target, lens, shake=0.0):
        pos, target = V(pos), V(target)
        s = self.seconds
        pos += V((math.sin(s * 1.7) * 0.012, math.sin(s * 1.1) * 0.012, math.sin(s * 2.3) * 0.009))
        if shake:
            pos += V((math.sin(s * 71), math.sin(s * 57), math.sin(s * 83))) * shake
        self.camera.location = pos
        self.camera.rotation_euler = (target - pos).to_track_quat("-Z", "Y").to_euler()
        self.camera.data.lens = lens

    def place_ladder(self, base, lean, turn=0.0):
        """lean: degrees from upright; positive tips the top toward -Y before turning."""
        self.ladder.location = base
        self.ladder.rotation_euler = (math.radians(lean), 0, math.radians(turn))

    def balloons_at(self, count, anchor, drift=V((0, 0, 0)), popping=()):
        s = self.seconds
        lines = []
        for i, o in enumerate(self.balloons):
            o.hide_render = o.hide_viewport = i >= count
            sway = V((math.sin(s * 1.9 + i), math.cos(s * 1.6 + i * 2.1), math.sin(s * 2.2 + i * 0.7))) * 0.025
            height = self.spots[i].z / 2.5
            p = anchor + self.spots[i] + sway + drift * height
            o.location = p
            o.scale = (1, 1, 1)
            if i < count:
                low = p - V((0, 0, 0.23))
                lines.append([anchor, anchor.lerp(low, 0.5) + V((0, 0, -0.06)), low])
        set_lines(self.strings, lines)
        burst = [(i, age) for i, age in popping][-5:]
        for k, shard in enumerate(self.shards):
            n, j = divmod(k, 6)
            shard.hide_render = shard.hide_viewport = n >= len(burst)
            if n < len(burst):
                i, age = burst[n]
                a = j / 6 * math.tau + i
                spread = 0.16 + age * 1.6
                shard.location = anchor + self.spots[i] + V((math.cos(a) * spread, -0.05, math.sin(a) * spread))
                shard.rotation_euler = (a * 3, a * 5, a)

    def popping(self, count_at, t, dur):
        """Count now, plus the balloons that burst in the last few frames."""
        now = count_at(t)
        recent = []
        for back in (3, 2, 1):
            before = count_at(max(0.0, t - back / FPS / dur))
            mid = count_at(max(0.0, t - (back - 1) / FPS / dur))
            recent += [(i, (back - 1) / FPS) for i in range(mid, before)]
        return now, recent

    def air_jet(self, start, direction):
        s = self.seconds
        d = V(direction).normalized()
        side = d.orthogonal().normalized()
        other = d.cross(side)
        lines = []
        for k in range(14):
            f = (s * 3.5 + k * 0.173) % 1.0
            a = k * 2.4
            off = (side * math.cos(a) + other * math.sin(a)) * (0.03 + 0.22 * f)
            p = start + d * (0.1 + 1.3 * f) + off
            lines.append([p, p + d * (0.1 + 0.15 * f)])
        set_lines(self.air, lines)

    def hold_blower(self, direction):
        hand = self.man.point("hand_r")
        d = V(direction).normalized()
        self.blower.location = hand
        self.blower.rotation_euler = d.to_track_quat("X", "Z").to_euler()
        show(self.blower, True)
        self.air_jet(hand + d * 0.82 + V((0, 0, -0.15)), d)

    def belt(self):
        return self.man.point("hips") + V((0, -0.1, 0.08))

    # ---------- everything that depends on time ----------
    def set_frame(self, frame):
        beats = self.plan["beats"]
        k = max(i for i, b in enumerate(beats) if b["start"] <= frame)
        beat = beats[k]
        dur = beat["frames"] / FPS
        t = clip((frame - beat["start"]) / max(1, beat["frames"] - 1))
        self.seconds = frame / FPS
        done = {b["action"] for b in beats[:k]}
        self.reset(done)
        getattr(self, "a_" + beat["action"])(t, t * dur, dur)

    def reset(self, done):
        """Where things are, given what has already happened."""
        kite = self.item_at + V((0, 0, math.sin(self.seconds * 1.3) * 0.04))
        self.item.location = kite
        self.item.rotation_euler = (
            self.item_rotation[0],
            self.item_rotation[1],
            self.item_rotation[2] + math.sin(self.seconds * 1.8) * 0.05,
        )
        low = kite + V((0.0, 0.0, -0.45))
        set_lines(self.item_string, [[low, low + V((0.25, -0.15, -0.9)),
                                      low + V((0.18 + math.sin(self.seconds) * 0.08, -0.2, -2.0))]])
        show(self.item, True)
        if not self.item_tether:
            set_lines(self.item_string, [])
        self.chair.rotation_euler = (0, 0, 0)
        self.chair.location = V((-3.7, 3.4, 0))
        self.place_ladder(V((-4.25, 0.9, 0)), -14, 90)          # against the side fence
        if "chair_tips" in done:
            self.chair.location, self.chair.rotation_euler = V((-0.7, 1.2, 0.22)), (0, math.radians(-90), 0.5)
            self.place_ladder(V((-1.6, 1.9, 0.05)), 89, 55)
        elif "ladder_on_chair" in done:
            self.chair.location = V((0.15, 1.85, 0))
            self.place_ladder(V((0.15, 1.75, self.seat)), -22)
        elif done & {"fetch_ladder", "ladder_too_short"}:
            self.place_ladder(V((0.15, 2.2, 0)), -14)
        show(self.chair, True)
        show(self.ladder, True)
        show(self.blower, False)
        set_lines(self.air, [])
        self.balloons_at(0, V((0, 0, -50)))

    def a_stuck_in_tree(self, t, s, dur):
        self.man.apply(SPOT + V((-0.3, -0.25, 0)), AWAY, mix(POSES["stand"], POSES["look_up"], ease(t, 0.1, 0.45)))
        k = self.item_at
        self.look(V((-1.5, -3.7, 0.8)).lerp(V((-1.2, -3.1, 0.7)), t),
                  V((0.2, 1.0, 1.5)).lerp(V((0.3, k.y, 3.3)), ease(t, 0.2, 0.85)), 24)

    def a_jump_and_miss(self, t, s, dur):
        P = POSES
        pose = timeline([(0, P["stand"]), (0.2, P["crouch"]), (0.3, P["jump"]), (0.46, P["jump"]),
                         (0.56, P["crouch"]), (0.68, flail_pose(t * 6)), (0.84, P["sit"]), (1, P["sit"])], t)
        u = clip((t - 0.22) / 0.3)
        back = ease(t, 0.58, 0.8)
        pos = SPOT + V((0, -0.55 * back, 0.85 * math.sin(math.pi * u)))
        self.man.apply(pos, AWAY, pose)
        self.look(V((-4.7, -1.0, 1.0)).lerp(V((-4.2, -0.8, 1.0)), t), (0.4, 0.8, 2.6), 26,
                  0.035 * (1 - ease(t, 0.8, 0.92)) if t > 0.8 else 0)

    def a_fetch_ladder(self, t, s, dur):
        end = V((-3.55, 0.9, 0))
        go = 0.66 * dur
        distance = min(self.man.speed * go, 3.4)
        start = end + V((distance, -0.3, 0))
        w = min(1.0, s / go)
        pos = start.lerp(end, w)
        self.man.apply(pos, facing(end - start), mix(POSES["stand"], POSES["carry"], ease(t, 0.7, 0.86)),
                       walk=1.0, walk_time=min(s, go), weight=ease(t, 0.6, 0.72))
        lift = ease(t, 0.76, 0.96)
        if lift > 0:
            hands = (self.man.point("hand_l") + self.man.point("hand_r")) / 2
            a = self.ladder.location.copy()
            self.ladder.location = a.lerp(hands + V((0.0, 0, -0.65)), lift)
            self.ladder.rotation_euler = (math.radians(lerp(-14, 8, lift)), 0, math.pi / 2)
        self.look(V((-1.3, -4.2, 1.15)).lerp(V((-1.9, -3.7, 1.25)), t),
                  (lerp(pos.x, -3.7, 0.4), 0.8, 1.0), 34)

    def a_ladder_too_short(self, t, s, dur):
        self.chair.location = V((-3.7, 3.4, 0))
        self.place_ladder(V((0.15, 2.2, 0)), -14)
        pose = timeline([(0, POSES["look_up"]), (0.66, POSES["look_up"]), (0.82, POSES["shrug"]),
                         (1, POSES["shrug"])], t)
        self.man.apply(V((-0.75, 1.55, 0)), facing(V((0.8, 0.25, 0))), pose)
        k = self.item_at
        self.look(V((1.7, -4.3, 0.45)).lerp(V((1.4, -4.8, 0.35)), t),
                  V((-0.1, 2.0, 1.7)).lerp(V((0.1, 1.2, 3.0)), ease(t, 0.25, 0.75)), 24)

    def a_ladder_on_chair(self, t, s, dur):
        self.chair.location = V((0.15, 1.85, 0))
        self.place_ladder(V((0.15, 1.75, self.seat)), -22)
        axis = V((0, math.sin(math.radians(22)), math.cos(math.radians(22))))
        up = lerp(0.02, 0.62, ease(t, 0.05, 0.95))
        feet = V((0.15, 1.57, self.seat)) + axis * (up * 1.6)
        self.man.apply(feet, AWAY, climb_pose(s * 0.85))
        self.look(V((-3.5, -1.5, 1.2)).lerp(V((-3.0, -1.2, 2.0)), t),
                  V((0.2, 1.8, 1.45)).lerp(V((0.2, 2.0, 2.2)), t), 32)

    def a_chair_tips(self, t, s, dur):
        u = clip((t - 0.28) / 0.34)
        fall = u * u
        wobble = math.sin(s * 17) * 5 * ease(t, 0.0, 0.2) * (1 - ease(t, 0.26, 0.34))
        angle = wobble + 92 * fall
        edge = V((0.15, 1.62, 0))
        turn = Matrix.Rotation(math.radians(angle), 4, "X")
        self.chair.location = edge + turn @ (V((0.15, 1.85, 0)) - edge) + V((0, 0, 0.05 * fall))
        self.chair.rotation_euler = (math.radians(angle), 0, 0.2 * fall)
        base = V((0.15, 1.75, self.seat)).lerp(V((0.95, 2.0, 0.06)), fall)
        self.place_ladder(base, lerp(-22 + wobble, 89, fall), 14 * fall)
        start = V((0.15, 1.95, self.seat + 1.55))
        hips = V((lerp(start.x, 0.05, u), lerp(start.y, 0.35, u), lerp(start.z, 0.17, fall)))
        sit = ease(t, 0.78, 0.96)
        pose = timeline([(0, climb_pose(0.2)), (0.22, flail_pose(s * 2)), (0.6, flail_pose(s * 2)),
                         (0.68, POSES["dangle"]), (0.78, POSES["dangle"]), (0.96, POSES["sit"]),
                         (1, POSES["sit"])], t)
        self.man.apply(hips, AWAY, pose, pitch=-84 * fall * (1 - sit), ground="hips")
        hit = max(0.0, 1 - abs(t - 0.66) / 0.07) if t >= 0.62 else 0
        self.look(V((-4.4, -0.3, 1.2)).lerp(V((-3.9, -0.5, 1.1)), t),
                  V((0.2, 1.3, 1.5)).lerp(V((0.2, 0.8, 0.7)), ease(t, 0.3, 0.7)), 30, 0.05 * hit)

    def _stand_with_balloon(self, pos, pose, count=1, drift=V((0, 0, 0))):
        self.man.apply(pos, FRONT, pose)
        self.balloons_at(count, self.belt(), drift)

    def a_tie_one_balloon(self, t, s, dur):
        pose = timeline([(0, POSES["tie"]), (0.55, POSES["tie"]), (0.75, POSES["look_up"]),
                         (1, POSES["look_up"])], t)
        self.man.apply(V((1.2, 0.0, 0)), FRONT, pose)
        belt = self.belt()
        rise = ease(t, 0.3, 0.72)
        self.balloons_at(1, belt)
        o = self.balloons[0]
        o.location = (belt + V((0.05, -0.32, 0.12))).lerp(o.location, rise)
        low = o.location - V((0, 0, 0.23))
        set_lines(self.strings, [[belt, belt.lerp(low, 0.5) + V((0.05, -0.05, -0.05)), low]])
        self.look(V((0.8, -2.9, 1.35)).lerp(V((0.9, -3.5, 1.6)), ease(t, 0.3, 0.8)),
                  V((1.2, 0, 1.2)).lerp(V((1.25, 0, 1.75)), ease(t, 0.3, 0.8)), 38)

    def a_balloon_too_weak(self, t, s, dur):
        hop = math.sin(s * 8.5)
        trying = 1 - ease(t, 0.62, 0.72)
        flap = actor.pose(ua_l=(0, 1, 0.45 * hop), ua_r=(0, 1, 0.45 * hop), fa_l=(0.1, 1, 0.8 * hop),
                          fa_r=(0.1, 1, 0.8 * hop), head=(-15, 0))
        pose = mix(POSES["shrug"], flap, trying)
        self._stand_with_balloon(V((1.2, 0, max(0, hop) * 0.16 * trying)), pose,
                                 drift=V((math.sin(s * 2) * 0.12, 0, max(0, -hop) * 0.2 * trying)))
        self.look((0.7, -4.9, 0.9), (1.2, 0, 1.45), 40)

    def a_tie_many_balloons(self, t, s, dur):
        count = 1 + int(100 * ease(t, 0.04, 0.78))
        pose = timeline([(0, POSES["tie"]), (0.3, POSES["tie"]), (0.5, POSES["look_up"]),
                         (0.8, POSES["look_up"]), (0.95, POSES["dangle"]), (1, POSES["dangle"])], t)
        self._stand_with_balloon(V((1.2, 0, 0.35 * ease(t, 0.8, 1.0))), pose, count)
        w = ease(t, 0.05, 0.75)
        self.look(V((0.8, -4.0, 1.5)).lerp(V((2.4, -9.0, 1.7)), w),
                  V((1.2, 0, 1.55)).lerp(V((1.2, 0, 2.35)), w), 32)

    def a_shoot_past(self, t, s, dur):
        u = clip((t - 0.06) / 0.94)
        rise = u * u * 0.6 + u * 0.4
        k = self.item_at
        pos = V((lerp(1.2, 1.9, u), lerp(0.0, k.y - 0.7, ease(u, 0, 0.5)), 1.25 + 14.5 * rise))
        look_down = actor.pose(**{n: v for n, v in POSES["dangle"].items() if n != "head"}, head=(28, -15))
        self.man.apply(pos, FRONT, look_down, ground="hips", roll=4 * math.sin(s * 4))
        self.balloons_at(101, self.belt(), V((0, 0, -0.35 * u)))
        aim = V((0.9, k.y, k.z - 0.6)).lerp(pos + V((0, 0, 0.9)), ease(t, 0.5, 0.88))
        self.look(V((5.0, -6.0, 4.6)).lerp(V((5.4, -6.6, 5.6)), t), aim, 28)

    def a_leaf_blower_steer(self, t, s, dur):
        pos = V((1.0 + 2.6 * t * t, 0.0, 16.0 + math.sin(s * 2) * 0.12))
        self.man.apply(pos, FRONT, POSES["blower"], ground="hips", roll=-9 * ease(t, 0.2, 0.7))
        self.balloons_at(101, self.belt(), V((-0.45 * ease(t, 0.2, 0.9), 0, 0)))
        self.hold_blower((-1, -0.12, -0.12))
        self.look(V((-0.2, -6.0, 17.2)).lerp(V((1.4, -5.4, 16.9)), t), (pos.x - 0.1, 0, pos.z + 0.95), 32)

    def a_blown_across_town(self, t, s, dur):
        start, end = V((3.6, 0.0, 17.0)), V((44.0, 52.0, 21.0))
        w = t * 0.35 + ease(t) * 0.65
        pos = start.lerp(end, w) + V((math.sin(s * 2.1) * 0.35, 0, math.sin(s * 3) * 0.3))
        travel = (end - start).normalized()
        self.man.apply(pos, facing(V((-0.4, -1, 0))) + math.sin(s * 2.4) * 0.35, POSES["blower"],
                       ground="hips", roll=14 * math.sin(s * 3.1))
        self.balloons_at(101, self.belt(), -travel * 0.6)
        self.hold_blower(-travel + V((0, 0, 0.05)))
        cam = pos + V((-6.0, -6.5, 4.6)).lerp(V((-4.5, -7.8, 5.6)), t)
        self.look(cam, pos + V((1.0, 1.5, -0.6)), 28)

    def a_pop_balloons(self, t, s, dur):
        pos = V((lerp(3.2, 0.3, ease(t)), 0.0, 16.0 - 6.0 * t * t))
        reach = actor.pose(**{n: v for n, v in POSES["pop"].items() if n not in ("ua_r", "fa_r")},
                           ua_r=(0.6 + 0.2 * math.sin(s * 13), 0.45, 0.6), fa_r=(0.15, 0.1 * math.sin(s * 9), 1))
        self.man.apply(pos, FRONT, reach, ground="hips", roll=5 * math.sin(s * 2.2))
        count, burst = self.popping(lambda x: 101 - int(66 * clip((x - 0.08) / 0.9)), t, dur)
        self.balloons_at(count, self.belt(), V((0, 0, 0.1 * t)), burst)
        self.look(pos + V((1.0, -5.6, -0.9)), pos + V((0, 0, 1.35)), 32)

    def perch(self):
        return self.item_at + V((-0.95, -0.05, -0.1))

    def a_land_on_tree(self, t, s, dur):
        seat = self.perch()
        u = 1 - (1 - clip(t / 0.82)) ** 2
        pos = (seat + V((0.4, -0.5, 4.6))).lerp(seat, u)
        pose = mix(POSES["dangle"], POSES["perch"], ease(t, 0.55, 0.85))
        self.man.apply(pos, FRONT, pose, ground="hips", roll=6 * math.sin(s * 3) * (1 - t))
        count, burst = self.popping(lambda x: 35 - int(28 * clip((x - 0.1) / 0.75)), t, dur)
        self.balloons_at(count, self.belt(), V((0.1 * t, 0, -0.25 * ease(t, 0.7, 1))), burst)
        k = self.item_at
        self.look(V((-4.6, -6.6, 7.4)).lerp(V((-3.4, -5.6, 6.4)), t),
                  (pos + V((0.3, 0, 0.5))).lerp(V((k.x - 0.5, k.y, k.z + 0.5)), ease(t, 0.5, 0.95)), 32,
                  0.04 * max(0.0, 1 - abs(t - 0.82) / 0.07))

    def a_both_stuck(self, t, s, dur):
        swing = math.sin(s * 9)
        wave = actor.pose(**{n: v for n, v in POSES["wave"].items() if n != "fa_r"}, fa_r=(0.05, 0.1 + 0.5 * swing, 1))
        pose = timeline([(0, POSES["perch"]), (0.3, POSES["perch"]), (0.42, wave), (0.7, wave),
                         (0.84, POSES["perch"]), (1, POSES["perch"])], t)
        self.man.apply(self.perch(), FRONT, pose, ground="hips")
        self.balloons_at(7, self.belt(), V((0.15 + math.sin(s) * 0.1, 0, -0.3)))
        k, w = self.item_at, ease(t, 0.35, 1.0)
        self.look(V((0.0, -5.2, 6.0)).lerp(V((0.8, -11.0, 4.2)), w),
                  V((k.x - 0.5, k.y, k.z + 0.3)).lerp(V((-0.3, 2.0, 4.8)), w), 32)

    def a_shrug(self, t, s, dur):
        pose = mix(POSES["stand"], POSES["shrug"], ease(t, 0.15, 0.4))
        self.man.apply(SPOT + V((0, -0.6, 0)), FRONT, pose)
        self.look(V((0.2, -3.6, 1.4)).lerp(V((0.3, -3.0, 1.5)), t), (0.45, 0, 1.2), 36)

    def a_walk_to_house(self, t, s, dur):
        start, end = V((0.6, -0.8, 0)), V((-6.0, 4.5, 0))
        go = (end - start).normalized()
        pos = start + go * min(self.man.speed * s, (end - start).length)
        self.man.apply(pos, facing(go), None, walk=1.0, walk_time=s)
        self.look(pos + V((3.0, -3.6, 1.5)), pos + V((-0.8, 0.6, 1.1)), 30)


# ------------------------------------------------------------------ rendering
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", default="plan.json")
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--shards", type=int, default=1)
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    with open(args.plan) as f:
        plan = json.load(f)
    out = os.path.abspath(args.out or ("stills" if args.stills else "frames"))
    os.makedirs(out, exist_ok=True)

    started = time.time()
    if plan.get("mode") == "free":
        from free_scene import FreeShow
        stage = FreeShow(plan)
    else:
        stage = Show(plan)
    print(f"World built in {time.time() - started:.0f} s", flush=True)

    if args.stills:
        jobs = [(b["start"] + int(STILL_AT.get(b["action"], 0.6) * (b["frames"] - 1)), f"beat_{i + 1:02d}")
                for i, b in enumerate(plan["beats"])][args.shard::args.shards]
    else:
        jobs = [(f, f"{f:05d}") for f in range(args.shard, plan["total"], args.shards)]
    for n, (frame, name) in enumerate(jobs, 1):
        t0 = time.time()
        stage.set_frame(frame)
        stage.scene.render.filepath = os.path.join(out, name + ".jpg")
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {n}/{len(jobs)} {name} {time.time() - t0:.1f} s", flush=True)


if __name__ == "__main__":
    main()
