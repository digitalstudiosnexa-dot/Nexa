import bpy, math, random, sys
from mathutils import Vector

# ---- change these ----
CAPTIONS = ["You want to reach\nyour roof.", "But one balloon\ncan't lift you.",
            "So you tie on\ndozens.", "Now you can't\nget down."]
SHIRT = (1.0, 0.65, 0.02)
FPS, BEAT = 24, 60          # 60 frames = 2.5 seconds per caption
# ----------------------

random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(rgb, rough=0.7, glow=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if glow:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = glow
    return m

def finish(o, m, parent=None, smooth=False):
    o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def box(loc, size, m, parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.scale = [s / 2 for s in size]
    return finish(o, m, parent)

def ball(loc, r, m, parent=None, sz=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc, radius=r, segments=16, ring_count=10)
    o = bpy.context.object; o.scale.z = sz
    return finish(o, m, parent, True)

def rod(a, b, r, m, parent=None):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(location=(a + b) / 2, radius=r, depth=d.length, vertices=10)
    o = bpy.context.object
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return finish(o, m, parent, True)

grass, wall, roof = mat((0.08, 0.3, 0.04)), mat((0.8, 0.75, 0.65)), mat((0.35, 0.07, 0.04))
wood, glass = mat((0.3, 0.15, 0.06)), mat((0.1, 0.25, 0.4), 0.2)
skin, shirt, jeans = mat((0.65, 0.35, 0.2)), mat(SHIRT), mat((0.04, 0.07, 0.18))
hair, string = mat((0.04, 0.02, 0.01)), mat((0.8, 0.8, 0.8))

# yard, house, fence
box((0, 0, -0.1), (60, 60, 0.2), grass)
box((-3, 4, 1.5), (3.6, 3, 3), wall)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.9, depth=1.6, location=(-3, 4, 3.8),
                                rotation=(0, 0, math.pi / 4))
finish(bpy.context.object, roof)
box((-2.4, 2.49, 0.8), (0.7, 0.05, 1.6), wood)
for x in (-4, -3.2): box((x, 2.49, 1.9), (0.55, 0.05, 0.6), glass)
for i in range(-20, 21): box((i * 0.5, 7, 0.6), (0.4, 0.1, 1.2), wood)

# the man (move "man" and everything follows)
man = bpy.data.objects.new("man", None); sc.collection.objects.link(man)
for s in (-1, 1):
    rod((s * 0.16, 0, 0.9), (s * 0.2, 0, 0.1), 0.11, jeans, man)
    box((s * 0.2, -0.08, 0.06), (0.22, 0.38, 0.12), hair, man)
    rod((s * 0.3, 0, 1.55), (s * 0.55, 0, 1.0), 0.08, shirt, man)
    ball((s * 0.57, 0, 0.95), 0.09, skin, man)
    ball((s * 0.11, -0.27, 1.98), 0.04, hair, man)
rod((0, 0, 0.85), (0, 0, 1.6), 0.28, shirt, man)
ball((0, 0, 1.93), 0.3, skin, man)
ball((0, 0.05, 2.04), 0.3, hair, man, 0.8)

def key(o, path, frame, value):
    setattr(o, path, value); o.keyframe_insert(path, frame=frame)

# balloons: the first one at beat 2, the rest pop in at beat 3
colors = [mat(c, 0.25) for c in [(0.8, 0.02, 0.02), (0.02, 0.2, 0.8), (0.9, 0.6, 0.0),
                                 (0.05, 0.55, 0.1), (0.7, 0.03, 0.4)]]
spots = [(0.55, 0, 3.0)]
while len(spots) < 80:
    x, y, z = [random.uniform(-1, 1) for _ in range(3)]
    if x * x + y * y + z * z <= 1: spots.append((x * 1.3, y * 0.9, 3.7 + z * 1.1))
for i, p in enumerate(spots):
    grp = bpy.data.objects.new("b", None); sc.collection.objects.link(grp); grp.parent = man
    ball(p, 0.27, colors[i % 5], grp, 1.2)
    rod((0.57 if i == 0 else 0, 0, 0.95 if i == 0 else 1.6), (p[0], p[1], p[2] - 0.3), 0.006, string, grp)
    f = BEAT if i == 0 else BEAT * 2 + int(i / 80 * 40)
    for fr, v in ((1, True), (f, False)):
        for o in [grp, *grp.children]:
            key(o, "hide_render", fr, v); key(o, "hide_viewport", fr, v)

# movement
for fr, z in [(1, 0), (BEAT + 15, 0), (BEAT + 27, 0.45), (BEAT + 39, 0), (BEAT * 2 + 30, 0),
              (BEAT * 3, 2.2), (BEAT * 4, 9.5)]:
    key(man, "location", fr, (0, 0, z))

# camera follows him up
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
cam.data.lens = 32; sc.camera = cam
target = bpy.data.objects.new("target", None); sc.collection.objects.link(target)
con = cam.constraints.new('TRACK_TO'); con.target = target
con.track_axis, con.up_axis = 'TRACK_NEGATIVE_Z', 'UP_Y'
for fr, c, t in [(1, (1.5, -9, 2.6), (-1, 0, 2.2)), (BEAT * 2, (1, -9, 2.8), (-0.3, 0, 2.3)),
                 (BEAT * 3, (1, -11.5, 4.5), (-0.5, 0, 4.6)), (BEAT * 4, (3, -13, 11), (-0.3, 0, 10.8))]:
    key(cam, "location", fr, c); key(target, "location", fr, t)

# captions stuck to the camera
white, black = mat((1, 1, 1), glow=1.0), mat((0, 0, 0))
for i, words in enumerate(CAPTIONS):
    for m, dx, depth in ((black, 0.006, -3.001), (white, 0.0, -3.0)):
        c = bpy.data.curves.new("t", 'FONT'); c.body = words; c.size = 0.17
        c.align_x = 'CENTER'; c.offset = 0.004 if m == black else 0.0
        o = bpy.data.objects.new("cap", c); sc.collection.objects.link(o)
        c.materials.append(m); o.parent = cam; o.location = (dx, -0.9 - dx, depth)
        o.visible_shadow = False
        for fr, v in ((1, i != 0), (i * BEAT + 1, False), ((i + 1) * BEAT + 1, i < 3)):
            key(o, "hide_render", fr, v)

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3; sun.rotation_euler = (math.radians(45), 0, math.radians(30))
sc.world = bpy.data.worlds.new("sky"); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.25, 0.55, 0.95, 1); bg.inputs["Strength"].default_value = 0.8

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 12; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.view_settings.view_transform = 'Standard'
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, BEAT * 4
sc.render.use_persistent_data = True

if "test" in sys.argv:
    for f in (30, 76, 160, 235):
        sc.frame_set(f); sc.render.filepath = f"/home/claude/still{f}.png"
        bpy.ops.render.render(write_still=True)
else:
    sc.render.image_settings.file_format = 'FFMPEG'
    sc.render.ffmpeg.format, sc.render.ffmpeg.codec = 'MPEG4', 'H264'
    sc.render.filepath = "//balloon.mp4"
    bpy.ops.render.render(animation=True)
