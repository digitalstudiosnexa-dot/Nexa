"""Draws free stories in Blender: the same world as scene_assets.py, moved by choreo.py."""
import math
import os

import bpy
from mathutils import Matrix, Vector

import choreo
import scene_assets as base
import cartoon_characters
from actor import POSES, mix, pose, walk_pose

V = Vector
# where each place's stage sits in the world, and its turn
STAGES = {"yard": (V((0.8, -1.5, 0.0)), 0.0), "field": (V((0.0, -11.0, 0.0)), 0.0),
          "street": (V((-1.0, 17.0, 0.02)), math.pi)}
# furthest the camera may stand back, in metres
REACH = {"yard": 16.0, "field": 9.0, "street": 6.5}
# sun colour, sun strength, sky strength, exposure
LIGHT = {"day": ((1.0, 0.92, 0.8), 3.6, 0.9, 0.45), "golden": ((1.0, 0.62, 0.3), 3.8, 0.65, 0.45),
         "dusk": ((0.45, 0.55, 1.0), 1.7, 0.4, 0.55)}
EXTRA_POSES = {"wave_up": pose(ua_r=(0.15, 0.95, 0.4), fa_r=(0.05, 0.1, 1), ua_l=(0.05, 0.3, -1))}


class FreeShow(base.Show):
    def build_cast(self):
        plan = self.plan
        self.origin, self.turn = STAGES[plan["place"]]
        self.to_world = Matrix.Translation(self.origin) @ Matrix.Rotation(self.turn, 4, "Z")
        self.girl = cartoon_characters.load_girl()
        self.girl.apply(self.to_world @ V((2.2, 0.45, 0)), self.turn)
        color, energy, sky, exposure = LIGHT[plan["mood"]]
        sun = bpy.data.objects["sun"].data
        sun.color, sun.energy = color, energy
        self.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = sky
        self.exposure = exposure

        self.library, self.dims = {}, {}
        for item_id, item in plan["items"].items():
            self.library[item_id], self.dims[item_id] = self.build_item(item_id, item)
        self.heroes = {i: base.instance(col, V((0, 0, -50))) for i, col in self.library.items()}
        self.pool = {i: [base.instance(col, V((0, 0, -50))) for _ in range(14)]
                     for i, col in self.library.items()}
        self.states = choreo.timeline_states(plan["beats"], self.dims)

    def render_settings(self):
        super().render_settings()
        if self.plan.get("quality") == "high":
            sc = self.scene
            sc.render.resolution_x, sc.render.resolution_y = 720, 1280
            sc.cycles.samples, sc.cycles.adaptive_threshold = 28, 0.04
            sc.render.image_settings.quality = 96

    def build_item(self, item_id, item):
        """A hidden collection with the model at the right size, standing on 0,0,0."""
        before = set(bpy.data.objects)
        if item["file"] and item["file"].startswith("generic_passenger_car_pack"):
            meshes = []                          # the pack is already split into cars; take one
            for o in self.cars[0].objects:
                data = o.data.copy()
                data.transform(Matrix.Rotation(math.pi / 2, 4, "Z") @ o.matrix_world)
                meshes.append(base.link(bpy.data.objects.new(f"{item_id}_{o.name}", data)))
            bpy.context.view_layer.update()
        elif item["file"]:
            meshes = base.flatten(base.import_glb_file(os.path.join(base.ASSETS, item["file"])))
        else:
            base.procedural_item(item_id, item["fallback"], item["size"])
            bpy.context.view_layer.update()
            made = [o for o in bpy.data.objects if o not in before]
            meshes = base.flatten(made)
        if not meshes:
            raise SystemExit(f"{item_id}: the model has no meshes")
        if item["file"] and item["fallback"] == "kite":      # that model comes with its own string
            for o in [o for o in meshes if o.data.materials and o.data.materials[0].name.startswith("string")]:
                meshes.remove(o)
                bpy.data.objects.remove(o)
        rx, ry, rz = (math.radians(v) for v in item["rotation"])
        turn = (Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X"))
        for o in meshes:
            o.data.transform(turn)
        points = base.verts(meshes)
        lo, hi = points.min(0), points.max(0)
        longest = float((hi - lo).max())
        if longest <= 1e-6:
            raise SystemExit(f"{item_id}: the model has no size")
        scale = item["size"] / longest
        move = (Matrix.Scale(scale, 4) @ Matrix.Translation(
            (-float(lo[0] + hi[0]) / 2, -float(lo[1] + hi[1]) / 2, -float(lo[2]))))
        for o in meshes:
            o.data.transform(move)
            o.data.update()
        dims = tuple(float(v) * scale for v in (hi - lo))
        print(f"item {item_id}: {dims[0]:.2f} x {dims[1]:.2f} x {dims[2]:.2f} m", flush=True)
        return base.collection(meshes, "item_" + item_id), dims

    def place(self, obj, state):
        obj.location = self.to_world @ V(state["pos"])
        rx, ry, rz = state["rot"]
        obj.rotation_euler = (rx, ry, rz + self.turn)
        obj.scale = (state["scale"],) * 3
        obj.hide_render = obj.hide_viewport = False

    def set_frame(self, frame):
        beats = self.plan["beats"]
        k = max(i for i, b in enumerate(beats) if b["start"] <= frame)
        beat = beats[k]
        t = choreo.clip((frame - beat["start"]) / max(1, beat["frames"] - 1))
        self.seconds = frame / base.FPS
        self.scene.view_settings.exposure = self.exposure
        shot, _ = choreo.play(beat["action"], beat["item"], self.states[k], self.dims, t,
                              beat["frames"] / base.FPS, seed=k)

        for obj in [*self.heroes.values(), *(o for group in self.pool.values() for o in group)]:
            obj.hide_render = obj.hide_viewport = True
        for item_id, state in shot["items"].items():
            if state["visible"] and item_id == beat["item"]:
                self.place(self.heroes[item_id], state)
        used = {}
        for state in shot["copies"]:
            n = used.get(state["id"], 0)
            self.place(self.pool[state["id"]][n], state)
            used[state["id"]] = n + 1
        self.pose_man(shot["man"])
        camera = shot["camera"]
        pos, lens = choreo.keep_close(camera, REACH[self.plan["place"]])
        self.look(self.to_world @ V(pos), self.to_world @ V(camera["target"]), lens, camera["shake"])

    def pose_man(self, state):
        first, second, weight = state["pose"]
        poses = {**POSES, **EXTRA_POSES}
        target = mix(poses[first], poses[second], weight)
        ground, position = state["ground"], V(state["pos"])
        if state["walk"]:
            step = walk_pose(state["walk_time"])
            if first != "stand":
                step.update({k: v for k, v in target.items() if k.startswith(("ua_", "fa_"))})
            target = step
        if ground == "hips_low":                 # flat on his back
            ground, position = "hips", position + V((0, 0, 0.2))
        self.man.apply(self.to_world @ position, state["yaw"] + self.turn, target,
                       pitch=state["pitch"], roll=state["roll"], ground=ground)
