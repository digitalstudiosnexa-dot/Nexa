"""Flat 2D cartoon character builder and renderer-compatible actor wrapper."""

import math

import bpy
from mathutils import Matrix, Vector


COLLECTION = "Reference_Cartoon_Characters"
INK = (0.035, 0.025, 0.028, 1)
BOY_SKIN = (0.48, 0.255, 0.155, 1)
GIRL_SKIN = (0.72, 0.405, 0.255, 1)
HAIR = (0.045, 0.025, 0.035, 1)
TEAL = (0.035, 0.53, 0.49, 1)
TEAL_DARK = (0.02, 0.36, 0.34, 1)
PURPLE = (0.39, 0.19, 0.68, 1)
YELLOW = (1.0, 0.69, 0.055, 1)
NAVY = (0.075, 0.13, 0.29, 1)
RED = (0.91, 0.12, 0.13, 1)
SHOE = (0.12, 0.095, 0.19, 1)
WHITE = (0.98, 0.97, 0.91, 1)
MOUTH = (0.25, 0.015, 0.055, 1)
PLANT = (0.08, 0.52, 0.18, 1)
POT = (0.78, 0.25, 0.11, 1)


def material(name, rgba):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = 1.0
    return mat


MATERIALS = {
    "ink": material("cartoon_ink", INK),
    "boy_skin": material("cartoon_boy_skin", BOY_SKIN),
    "girl_skin": material("cartoon_girl_skin", GIRL_SKIN),
    "hair": material("cartoon_hair", HAIR),
    "teal": material("cartoon_teal", TEAL),
    "teal_dark": material("cartoon_teal_dark", TEAL_DARK),
    "purple": material("cartoon_purple", PURPLE),
    "yellow": material("cartoon_yellow", YELLOW),
    "navy": material("cartoon_navy", NAVY),
    "red": material("cartoon_red", RED),
    "shoe": material("cartoon_shoe", SHOE),
    "white": material("cartoon_white", WHITE),
    "mouth": material("cartoon_mouth", MOUTH),
    "plant": material("cartoon_plant", PLANT),
    "pot": material("cartoon_pot", POT),
}


def collection():
    old = bpy.data.collections.get(COLLECTION)
    if old:
        for obj in list(old.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new(COLLECTION)
    bpy.context.scene.collection.children.link(coll)
    return coll


def link(coll, obj):
    coll.objects.link(obj)
    return obj


def polygon(coll, name, points, mat_name, y=-0.02, outline=True, outline_width=0.025):
    mesh = bpy.data.meshes.new(name)
    points_3d = [(x, y, z - 0.28) for x, z in points]
    mesh.from_pydata(points_3d, [], [tuple(range(len(points_3d)))])
    mesh.materials.append(MATERIALS[mat_name])
    obj = link(coll, bpy.data.objects.new(name, mesh))
    if outline:
        outline_curve(coll, name + "_outline", points, "ink", y - 0.012, outline_width)
    return obj


def oval(coll, name, cx, cz, rx, rz, mat_name, y=-0.08, outline=True):
    points = [(cx + rx * math.cos(2 * math.pi * i / 32),
               cz + rz * math.sin(2 * math.pi * i / 32)) for i in range(32)]
    return polygon(coll, name, points, mat_name, y, outline)


def outline_curve(coll, name, points, mat_name="ink", y=-0.04, width=0.025, cyclic=True):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 12
    curve.bevel_depth = width
    curve.bevel_resolution = 3
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for bp, (x, z) in zip(spline.bezier_points, points):
        bp.co = (x, y, z - 0.28)
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    spline.use_cyclic_u = cyclic
    curve.materials.append(MATERIALS[mat_name])
    return link(coll, bpy.data.objects.new(name, curve))


def line(coll, name, points, y=-0.16, width=0.025, mat_name="ink"):
    return outline_curve(coll, name, points, mat_name, y, width, False)


def build_boy(coll, parent):
    cx = 0
    prefix = "Boy_"
    polygon(coll, prefix + "left_trouser", [(cx - .34, 1.48), (cx - .10, 1.48),
            (cx - .12, .52), (cx - .40, .52)], "navy")
    polygon(coll, prefix + "right_trouser", [(cx + .10, 1.48), (cx + .34, 1.48),
            (cx + .40, .52), (cx + .13, .52)], "navy")
    oval(coll, prefix + "left_shoe", cx - .30, .42, .31, .14, "red", -.18)
    oval(coll, prefix + "right_shoe", cx + .30, .42, .31, .14, "red", -.18)
    line(coll, prefix + "left_arm", [(cx - .38, 2.85), (cx - .76, 2.57),
         (cx - 1.02, 2.28), (cx - .73, 2.02), (cx - .48, 1.92)], -.10, .115, "teal")
    line(coll, prefix + "right_arm", [(cx + .38, 2.85), (cx + .76, 2.57),
         (cx + 1.02, 2.28), (cx + .73, 2.02), (cx + .48, 1.92)], -.10, .115, "teal")
    oval(coll, prefix + "left_hand", cx - .47, 1.91, .15, .15, "boy_skin", -.30)
    oval(coll, prefix + "right_hand", cx + .47, 1.91, .15, .15, "boy_skin", -.30)
    polygon(coll, prefix + "teal_top", [(cx-.38,3.08),(cx+.38,3.08),(cx+.52,2.78),
             (cx+.50,1.90),(cx+.36,1.70),(cx-.36,1.70),(cx-.50,1.90),(cx-.52,2.78)], "teal", -.18)
    polygon(coll, prefix + "front_pocket", [(cx-.25,2.22),(cx+.25,2.22),
             (cx+.25,1.94),(cx-.25,1.94)], "teal_dark", -.32)
    oval(coll, prefix + "left_ear", cx-.62,3.75,.17,.22,"boy_skin",-.18)
    oval(coll, prefix + "right_ear", cx+.62,3.75,.17,.22,"boy_skin",-.18)
    oval(coll, prefix + "head", cx,3.78,.61,.72,"boy_skin",-.23)
    polygon(coll, prefix + "flat_hair", [(cx-.56,4.12),(cx-.56,4.40),(cx-.48,4.49),
             (cx+.48,4.49),(cx+.56,4.40),(cx+.56,4.12)], "hair", -.38)
    line(coll, prefix + "left_brow", [(cx-.37,4.02),(cx-.12,4.02)], -.48, .035)
    line(coll, prefix + "right_brow", [(cx+.12,4.02),(cx+.37,4.02)], -.48, .035)
    for side in (-1, 1):
        ex = cx + side * .22
        oval(coll, prefix + f"eye_white_{side}", ex,3.78,.145,.20,"white",-.49)
        oval(coll, prefix + f"pupil_{side}", ex+side*.015,3.77,.064,.105,"ink",-.58,False)
        oval(coll, prefix + f"eye_glint_{side}", ex-.025,3.82,.025,.035,"white",-.64,False)
    oval(coll, prefix + "mouth", cx,3.36,.19,.25,"mouth",-.51)
    oval(coll, prefix + "tongue", cx,3.20,.105,.045,"red",-.59,False)
    for obj in list(coll.objects):
        if obj.parent is None and obj.name.startswith(prefix):
            obj.parent = parent


def build_girl(coll, parent):
    cx = 0
    prefix = "Girl_"
    polygon(coll, prefix + "left_leg", [(cx-.28,1.55),(cx-.04,1.55),(cx-.10,.55),(cx-.32,.55)], "yellow")
    polygon(coll, prefix + "right_leg", [(cx+.04,1.55),(cx+.28,1.55),(cx+.32,.55),(cx+.10,.55)], "yellow")
    oval(coll, prefix + "left_shoe", cx-.29,.42,.30,.14,"shoe",-.19)
    oval(coll, prefix + "right_shoe", cx+.29,.42,.30,.14,"shoe",-.19)
    line(coll, prefix + "left_arm", [(cx-.40,3.05),(cx-.67,2.80),(cx-.92,2.55),(cx-.76,2.35)], -.10,.115,"purple")
    oval(coll, prefix + "left_hand", cx-.76,2.34,.14,.14,"girl_skin",-.29)
    line(coll, prefix + "right_arm", [(cx+.40,3.02),(cx+.58,2.70),(cx+.62,2.25)], -.10,.115,"purple")
    oval(coll, prefix + "right_hand", cx+.62,2.22,.15,.15,"girl_skin",-.29)
    polygon(coll, prefix + "dress", [(cx-.38,3.17),(cx+.38,3.17),(cx+.52,2.72),
             (cx+.63,1.55),(cx-.63,1.55),(cx-.52,2.72)], "purple", -.20)
    oval(coll, prefix + "left_ear", cx-.61,3.78,.15,.20,"girl_skin",-.24)
    oval(coll, prefix + "right_ear", cx+.61,3.78,.15,.20,"girl_skin",-.24)
    oval(coll, prefix + "left_bun", cx-.55,4.36,.37,.39,"hair",-.18)
    oval(coll, prefix + "right_bun", cx+.55,4.36,.37,.39,"hair",-.18)
    oval(coll, prefix + "face", cx,3.82,.61,.70,"girl_skin",-.32)
    polygon(coll, prefix + "hair_top", [(cx-.54,4.15),(cx-.48,4.43),(cx-.25,4.58),
             (cx+.25,4.58),(cx+.48,4.43),(cx+.54,4.15)], "hair", -.40)
    polygon(coll, prefix + "headband", [(cx-.49,4.23),(cx-.42,4.39),(cx+.42,4.39),
             (cx+.49,4.23),(cx+.40,4.12),(cx-.40,4.12)], "yellow", -.52)
    line(coll, prefix + "left_brow", [(cx-.36,4.00),(cx-.12,4.00)], -.57,.035)
    line(coll, prefix + "right_brow", [(cx+.12,4.00),(cx+.36,4.00)], -.57,.035)
    for side in (-1,1):
        ex=cx+side*.22
        oval(coll, prefix + f"eye_white_{side}", ex,3.78,.145,.19,"white",-.58)
        oval(coll, prefix + f"pupil_{side}", ex+side*.015,3.77,.060,.095,"ink",-.66,False)
        oval(coll, prefix + f"eye_glint_{side}", ex-.025,3.82,.024,.032,"white",-.70,False)
    oval(coll, prefix + "mouth",cx,3.35,.18,.24,"mouth",-.60)
    oval(coll, prefix + "tongue",cx,3.20,.10,.04,"red",-.68,False)
    for obj in list(coll.objects):
        if obj.parent is None and obj.name.startswith(prefix):
            obj.parent = parent


class CartoonActor:
    def __init__(self, kind="boy"):
        self.kind = kind
        self.root = bpy.data.objects.new(kind + "_root", None)
        bpy.context.scene.collection.objects.link(self.root)
        coll = bpy.data.collections.get(COLLECTION)
        if coll is None:
            coll = bpy.data.collections.new(COLLECTION)
            bpy.context.scene.collection.children.link(coll)
        if kind == "girl":
            build_girl(coll, self.root)
        else:
            build_boy(coll, self.root)
        self.scale = 1.75 / 4.21
        self.root.scale = (self.scale, self.scale, self.scale)
        self.speed = 1.2
        self.hip_height = 1.14 * self.scale

    def apply(self, pos, yaw=0.0, target=None, walk=0.0, walk_time=0.0, weight=1.0,
              pitch=0.0, roll=0.0, ground="feet"):
        pos = Vector(pos)
        if ground == "hips":
            z = pos.z - self.hip_height
        elif ground == "seat":
            z = pos.z - 0.25 * self.scale
        else:
            z = pos.z
        if walk:
            z += max(0.0, math.sin(walk_time * math.tau / 1.15)) * 0.018
        sx = -self.scale if abs(math.cos(yaw)) < 0.3 else self.scale
        self.root.location = (pos.x, pos.y, z)
        self.root.scale = (sx, self.scale, self.scale)
        self.root.rotation_euler = (
            math.radians(pitch),
            math.radians(roll),
            0,
        )
        bpy.context.view_layer.update()

    def point(self, role):
        if role in ("hand_l", "hand_r"):
            side = -.47 if role == "hand_l" else .47
            local = Vector((side, -.15, 1.63))
        elif role == "hips":
            local = Vector((0, -.11, 1.14))
        elif role.startswith("foot"):
            local = Vector((-.20 if role.endswith("l") else .20, -.08, .20))
        else:
            local = Vector((0, -.15, 1.80))
        return self.root.matrix_world @ local

    def show(self, visible):
        for obj in self.root.children_recursive:
            obj.hide_render = obj.hide_viewport = not visible


def load_boy():
    return CartoonActor("boy")


def load_girl():
    return CartoonActor("girl")


def build_cartoon_characters(render=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coll = collection()
    boy_root = bpy.data.objects.new("Boy_root", None)
    girl_root = bpy.data.objects.new("Girl_root", None)
    for root in (boy_root, girl_root):
        bpy.context.scene.collection.objects.link(root)
    build_boy(coll, boy_root)
    build_girl(coll, girl_root)
    boy_root.location = (-1.35, 0, 0)
    girl_root.location = (1.15, 0, 0)

    scene = bpy.context.scene
    if render:
        cam_data = bpy.data.cameras.new("Cartoon_Front_Camera")
        cam = bpy.data.objects.new("Cartoon_Front_Camera", cam_data)
        coll.objects.link(cam)
        cam.location = (0, -14, 2.35)
        cam.rotation_euler = (math.pi / 2, 0, 0)
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = 8.6
        scene.camera = cam
        scene.render.resolution_x = 1200
        scene.render.resolution_y = 900
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = "//cartoon_characters.png"
    print("Created Boy and Girl cartoon characters")


if __name__ == "__main__":
    build_cartoon_characters(render=True)
