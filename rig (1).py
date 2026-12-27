"""Puts a skeleton inside the static 'man in white T-shirt' model and poses it."""
import bpy  # must come before bmesh
import bmesh
import numpy as np
from mathutils import Vector, Matrix

# joint positions measured on the model (x, y, height above the soles), in metres
J = {
    "pelvis": (0, -.11, .96), "waist": (0, -.11, 1.14), "chest": (0, -.11, 1.34),
    "neck": (0, -.12, 1.57), "head": (-.02, -.15, 1.68), "crown": (-.02, -.17, 1.90),
    "sh.L": (.18, -.10, 1.47), "el.L": (.245, -.07, 1.17), "wr.L": (.248, -.13, .93), "tip.L": (.245, -.17, .80),
    "sh.R": (-.20, -.10, 1.47), "el.R": (-.25, -.07, 1.16), "wr.R": (-.243, -.15, .91), "tip.R": (-.21, -.20, .77),
    "hip.R": (-.095, -.11, .95), "kn.R": (-.095, -.15, .52), "an.R": (-.045, -.085, .11), "toe.R": (-.05, -.30, .03),
    "hip.L": (.095, -.11, .95), "kn.L": (.135, -.09, .54), "an.L": (.105, .205, .23), "toe.L": (.115, .235, .03),
}
# bone: (start joint, end joint, parent bone)
BONES = [("hips", "pelvis", "waist", None), ("spine", "waist", "chest", "hips"),
         ("chest", "chest", "neck", "spine"), ("neck", "neck", "head", "chest"),
         ("head", "head", "crown", "neck")]
for s in "LR":
    BONES += [(f"clav.{s}", "neck", f"sh.{s}", "chest"), (f"arm.{s}", f"sh.{s}", f"el.{s}", f"clav.{s}"),
              (f"fore.{s}", f"el.{s}", f"wr.{s}", f"arm.{s}"), (f"hand.{s}", f"wr.{s}", f"tip.{s}", f"fore.{s}"),
              (f"thigh.{s}", f"hip.{s}", f"kn.{s}", "hips"), (f"shin.{s}", f"kn.{s}", f"an.{s}", f"thigh.{s}"),
              (f"foot.{s}", f"an.{s}", f"toe.{s}", f"shin.{s}")]


def _active(o, *others):
    for x in bpy.context.selected_objects:
        x.select_set(False)
    for x in (o, *others):
        x.select_set(True)
    bpy.context.view_layer.objects.active = o


def _dist(P, a, b, sx=1.0):
    k = np.array((sx, 1.0, 1.0))
    a, b, Q = np.array(J[a]) * k, np.array(J[b]) * k, P * k
    t = np.clip((Q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(Q - a - t[:, None] * (b - a), axis=1)


def _skin_vertices(body):
    """True where the texture under a vertex is skin coloured."""
    me = body.data
    nl = len(me.loops)
    uv = np.empty(nl * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2) % 1.0
    vi = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", vi)
    mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
    loop_mat = np.repeat(mi, [p.loop_total for p in me.polygons])
    skin = np.zeros(len(me.vertices), bool)
    for k, mat in enumerate(me.materials):
        link = mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].links[0]
        img = link.from_node.image
        w, h = img.size
        px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)
        sel = loop_mat == k
        c = px[(uv[sel, 1] * (h - 1)).astype(int), (uv[sel, 0] * (w - 1)).astype(int)]
        r, g, b = c[:, 0], c[:, 1], c[:, 2]
        hit = (r > b * 1.18) & (r > g * 1.04) & (r > .15)
        skin[vi[sel][hit]] = True
    return skin


def _smooth_step(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def _soften_shoulders(body, P, W, names, is_arm, rounds=40):
    """Fade from chest to upper arm, so the sleeve bends instead of tearing."""
    chest = names.index("chest")
    for s, side in (("L", 1), ("R", -1)):
        sh, el = np.array(J[f"sh.{s}"]), np.array(J[f"el.{s}"])
        t = (P - sh) @ ((el - sh) / np.linalg.norm(el - sh))        # metres down the arm
        near = (_dist(P, f"sh.{s}", f"el.{s}") < .11) & (t < .17) & (P[:, 2] > 1.2) & (P[:, 0] * side > .11)
        near &= is_arm | (P[:, 2] >= 1.36)
        fade = _smooth_step((t + .04) / .21)
        fade = np.where(is_arm, fade, fade * _smooth_step((P[:, 0] * side - .12) / .08))[near]
        W[near] = 0
        W[near, names.index(f"arm.{s}")] = fade
        W[near, chest] = 1 - fade

    # even out what is left; points at the same place count as one, so seams stay closed
    apart = is_arm & (P[:, 2] < 1.30)              # hands and elbows must not share with the body
    key = np.column_stack([np.round(P * 2000).astype(np.int64), apart])
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.ravel()
    count = weld.max() + 1
    size = np.bincount(weld, minlength=count)[:, None]
    V = np.zeros((count, W.shape[1]))
    np.add.at(V, weld, W)
    V /= size
    edges = np.empty(len(body.data.edges) * 2, np.int32)
    body.data.edges.foreach_get("vertices", edges)
    edges = edges.reshape(-1, 2)
    glued = (is_arm[edges[:, 0]] != is_arm[edges[:, 1]]) & (P[edges, 2].max(1) < 1.30)
    e = weld[edges[~glued]]
    a, b = np.concatenate([e[:, 0], e[:, 1]]), np.concatenate([e[:, 1], e[:, 0]])
    shoulder = np.minimum(np.linalg.norm(P - np.array(J["sh.L"]), axis=1),
                          np.linalg.norm(P - np.array(J["sh.R"]), axis=1))
    area = np.zeros(count, bool)
    area[weld[(shoulder < .19) & (P[:, 2] > 1.27) & ~apart]] = True
    keep = area[a]
    a, b = a[keep], b[keep]
    degree = np.bincount(a, minlength=count)
    move = area & (degree > 0)
    for _ in range(rounds):
        total = np.stack([np.bincount(a, weights=V[b, k], minlength=count) for k in range(V.shape[1])], 1)
        V[move] = 0.3 * V[move] + 0.7 * total[move] / degree[move][:, None]
    return V[weld]


def _split_arms(body):
    """The hands touch the hips on this model, so decide by shape which vertex is arm and which is body."""
    n = len(body.data.vertices)
    P = np.empty(n * 3); body.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3)
    names = [b[0] for b in BONES]
    W = np.zeros((n, len(names)))
    for v in body.data.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    D = np.stack([_dist(P, a, b) for _, a, b, _ in BONES], axis=1)
    arm_ids = {s: [names.index(f"{p}.{s}") for p in ("arm", "fore", "hand")] for s in "LR"}
    all_arm = arm_ids["L"] + arm_ids["R"]
    body_ids = [i for i, x in enumerate(names) if i not in all_arm and not x.startswith("clav")]
    d_body = np.min([_dist(P, "pelvis", "neck", .72) - .145] +
                    [_dist(P, f"hip.{s}", f"kn.{s}") - .085 for s in "LR"] +
                    [_dist(P, f"kn.{s}", f"an.{s}") - .065 for s in "LR"], axis=0)
    is_arm = np.zeros(n, bool)
    low = P[:, 2] < 1.36
    skin = _skin_vertices(body)
    for s in "LR":
        d = np.minimum.reduce([_dist(P, f"sh.{s}", f"el.{s}") - .055, _dist(P, f"el.{s}", f"wr.{s}") - .042,
                               _dist(P, f"wr.{s}", f"tip.{s}") - .05])
        sleeve = (P[:, 2] >= 1.30) & (d < d_body) & (d < .045)
        bare = (P[:, 2] < 1.30) & skin & (d < .06)
        side = low & (sleeve | bare)
        is_arm |= side
        ids = arm_ids[s]
        keep = np.zeros_like(W[side]); keep[:, ids] = W[side][:, ids]
        # blend the three arm bones smoothly by distance
        inv = 1.0 / (D[side][:, ids] + .004) ** 6
        keep[:, ids] = inv / inv.sum(1, keepdims=True)
        W[side] = keep
    rest = low & ~is_arm
    W[np.ix_(rest, [i for i in range(len(names)) if i not in body_ids])] = 0
    empty = rest & (W.sum(1) < 1e-4)
    near = np.array(body_ids)[D[empty][:, body_ids].argmin(1)]
    W[np.flatnonzero(empty), near] = 1
    W = _soften_shoulders(body, P, W, names, is_arm)
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)

    body.vertex_groups.clear()
    groups = [body.vertex_groups.new(name=x) for x in names]
    for i, g in enumerate(groups):
        q = np.round(W[:, i], 2)
        for w in np.unique(q[q > 0]):
            g.add(np.flatnonzero(q == w).tolist(), float(w), "REPLACE")
    # cut the few triangles that glue the hands to the jeans and shirt (below the armpit only)
    bm = bmesh.new(); bm.from_mesh(body.data)
    cut = [f for f in bm.faces if len({bool(is_arm[v.index]) for v in f.verts}) == 2
           and max(v.co.z for v in f.verts) < 1.30]
    doomed = len(cut)

    bmesh.ops.delete(bm, geom=cut, context="FACES_ONLY")
    bm.to_mesh(body.data); bm.free()
    print(f"rig: {is_arm.sum()} arm vertices, {doomed} joining triangles cut", flush=True)


def load_man(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix()
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    _active(meshes[0], *meshes[1:])
    bpy.ops.object.join()
    body = meshes[0]; body.name = "body"
    floor = min(v.co.z for v in body.data.vertices)
    body.data.transform(Matrix.Translation((0, 0, -floor)))

    # skeleton
    arm = bpy.data.objects.new("man", bpy.data.armatures.new("man"))
    bpy.context.scene.collection.objects.link(arm)
    _active(arm)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, a, b, parent in BONES:
        e = arm.data.edit_bones.new(name)
        e.head, e.tail = J[a], J[b]
        if parent:
            e.parent = arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")

    # weights: solve on a watertight low-poly copy, then copy them to the real mesh
    proxy = body.copy(); proxy.data = body.data.copy(); proxy.name = "proxy"
    bpy.context.scene.collection.objects.link(proxy)
    _active(proxy)
    proxy.data.remesh_voxel_size = 0.011
    bpy.ops.object.voxel_remesh()
    _active(arm, proxy)
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    weighted = sum(1 for v in proxy.data.vertices if v.groups)
    print(f"rig: {weighted}/{len(proxy.data.vertices)} proxy vertices weighted", flush=True)
    if weighted < 0.98 * len(proxy.data.vertices):
        raise RuntimeError("automatic weights failed")
    for name, *_ in BONES:
        body.vertex_groups.new(name=name)
    mod = body.modifiers.new("dt", "DATA_TRANSFER")
    mod.object = proxy
    mod.use_vert_data = True
    mod.data_types_verts = {"VGROUP_WEIGHTS"}
    mod.vert_mapping = "POLYINTERP_NEAREST"
    mod.layers_vgroup_select_src = "ALL"
    mod.layers_vgroup_select_dst = "NAME"
    _active(body)
    bpy.ops.object.modifier_apply(modifier="dt")
    bpy.data.objects.remove(proxy)
    _split_arms(body)
    body.parent = arm
    skin = body.modifiers.new("rig", "ARMATURE")
    skin.object = arm
    skin.use_deform_preserve_volume = False
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm


def apply_pose(arm, dirs, frame=None):
    """dirs = {bone: direction it should point}, in the man's own space (he faces -Y, +X is his left).
    Bones left out simply follow their parent."""
    posed = {}
    for name, *_ in BONES:
        b = arm.data.bones[name]
        if b.parent:
            base = posed[b.parent.name] @ b.parent.matrix_local.inverted() @ b.matrix_local
        else:
            base = b.matrix_local.copy()
        want = base
        if name in dirs:
            cur = (base.to_3x3() @ Vector((0, 1, 0))).normalized()
            q = cur.rotation_difference(Vector(dirs[name]).normalized())
            head = base.to_translation()
            want = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ base
        posed[name] = want
        pb = arm.pose.bones[name]
        pb.rotation_quaternion = (base.inverted() @ want).to_quaternion()
        if frame is not None:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
