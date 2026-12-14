"""Build the whole bookshelf scene and save bookshelf.blend.
blender -b --factory-startup --python-exit-code 1 -P build.py"""
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector, Euler

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bs_common as C
import bs_books as BK
import bs_materials as MT
from bs_common import MeshBuilder

RNG = random.Random(7)

# ---------------------------------------------------------------- dimensions (metres)
W, HGT, DEP = 1.8, 2.1, 0.35
TS = 0.022                      # side thickness
TB = 0.025                      # shelf board thickness
X_IN = W / 2 - TS               # 0.878 inner half width
Z_BOT = 0.105                   # top of bottom board
COMP_H = 0.373
Z_COMP = [Z_BOT + k * (COMP_H + TB) for k in range(5)]   # floor of each compartment
SAG = 0.0016
Y_FRONT = -DEP / 2


def sag(x, k):
    if k == 0:
        return 0.0
    t = x / X_IN
    return -SAG * (1 - t * t)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, 61
    return sc


# ---------------------------------------------------------------- shelf carcass
def add_box(mb, lo, hi, grain, seed, edge_dirs=(), nx=1, sagk=None):
    """Box with nx segments along X. Two UV sets are written later from 'grain'
    coordinates: we store them in a side list."""
    xs = [lo[0] + (hi[0] - lo[0]) * i / nx for i in range(nx + 1)]
    ys, zs = (lo[1], hi[1]), (lo[2], hi[2])
    idx = {}
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            for k, z in enumerate(zs):
                dz = sag(x, sagk) if sagk else 0.0
                idx[i, j, k] = mb.v((x, y, z + dz))
    faces = []
    for i in range(nx):
        faces.append(([idx[i, 0, 0], idx[i + 1, 0, 0], idx[i + 1, 0, 1], idx[i, 0, 1]], (0, -1, 0)))
        faces.append(([idx[i + 1, 1, 0], idx[i, 1, 0], idx[i, 1, 1], idx[i + 1, 1, 1]], (0, 1, 0)))
        faces.append(([idx[i, 0, 1], idx[i + 1, 0, 1], idx[i + 1, 1, 1], idx[i, 1, 1]], (0, 0, 1)))
        faces.append(([idx[i, 1, 0], idx[i + 1, 1, 0], idx[i + 1, 0, 0], idx[i, 0, 0]], (0, 0, -1)))
    faces.append(([idx[0, 1, 0], idx[0, 0, 0], idx[0, 0, 1], idx[0, 1, 1]], (-1, 0, 0)))
    faces.append(([idx[nx, 0, 0], idx[nx, 1, 0], idx[nx, 1, 1], idx[nx, 0, 1]], (1, 0, 0)))
    gi = "xyz".index(grain)
    for vids, n in faces:
        na = [abs(c) for c in n].index(1)
        inplane = [a for a in range(3) if a != na]
        if gi in inplane:
            ua, va = gi, [a for a in inplane if a != gi][0]
        else:
            ua, va = inplane
        uvs = []
        for vid in vids:
            co = mb.verts[vid]
            uvs.append((co[ua] + 0.5 + 3.0 * seed, co[va] + 0.37 * seed))
        mat = 1 if tuple(n) in edge_dirs else 0
        mb.f(vids, uvs, part=0, mat=mat)


def build_shelf(mats):
    mb = MeshBuilder()
    F, LX, RX = (0, -1, 0), (-1, 0, 0), (1, 0, 0)
    add_box(mb, (-W / 2, Y_FRONT, 0.0), (-X_IN, -Y_FRONT, HGT - 0.03), "z", 1, (F,))
    add_box(mb, (X_IN, Y_FRONT, 0.0), (W / 2, -Y_FRONT, HGT - 0.03), "z", 2, (F,))
    add_box(mb, (-W / 2 - 0.006, Y_FRONT - 0.012, HGT - 0.03), (W / 2 + 0.006, -Y_FRONT, HGT),
            "x", 3, (F, LX, RX))
    add_box(mb, (-X_IN, Y_FRONT, 0.08), (X_IN, 0.167, Z_BOT), "x", 4, (F,))
    add_box(mb, (-X_IN, -0.157, 0.0), (X_IN, -0.139, 0.08), "x", 5, ())
    for k in range(1, 5):
        add_box(mb, (-X_IN + 0.0005, Y_FRONT + 0.005, Z_COMP[k] - TB), (X_IN - 0.0005, 0.1665, Z_COMP[k]),
                "x", 5 + k, (F,), nx=16, sagk=k)
    add_box(mb, (-X_IN, 0.167, 0.08), (X_IN, 0.175, HGT - 0.03), "z", 11, ())
    bm = mb.to_bmesh()
    # second UV set 'grain' = copy of the unpacked coordinates; 'UVMap' gets packed
    uv0 = bm.loops.layers.uv["UVMap"]
    uvg = bm.loops.layers.uv.new("grain")
    for f in bm.faces:
        for l in f.loops:
            l[uvg].uv = l[uv0].uv
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("bookshelf_case")
    bm.to_mesh(me)
    bm.free()
    me.attributes.remove(me.attributes["part"])
    me.uv_layers.active = me.uv_layers["UVMap"]
    me.uv_layers["UVMap"].active_render = True
    ob = bpy.data.objects.new("bookshelf_case", me)
    C.get_collection("Shelf").objects.link(ob)
    me.materials.append(mats["oak"])
    me.materials.append(mats["oak_edge"])
    # pack the bake UVs (no rotation: grain stays aligned)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=False, margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.select_set(False)
    return ob


def build_label_holders(mats):
    mb = MeshBuilder()
    w, h, d = 0.064, 0.020, 0.0016
    lip_v, lip_h = 0.0035, 0.004

    def box(lo, hi, part, mat):
        xs, ys, zs = (lo[0], hi[0]), (lo[1], hi[1]), (lo[2], hi[2])
        id_ = {(i, j, k): mb.v((xs[i], ys[j], zs[k])) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
        quads = [((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)),
                 ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), ((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)),
                 ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))]
        for q in quads:
            mb.f([id_[c] for c in q], [(0.5, 0.5)] * 4, part=part, mat=mat)
    # brass frame lips (in front of the card), back plate
    box((-w / 2, -d, h / 2 - lip_v), (w / 2, 0, h / 2), 0, 0)
    box((-w / 2, -d, -h / 2), (w / 2, 0, -h / 2 + lip_v), 0, 0)
    box((-w / 2, -d, -h / 2 + lip_v), (-w / 2 + lip_h, 0, h / 2 - lip_v), 0, 0)
    box((w / 2 - lip_h, -d, -h / 2 + lip_v), (w / 2, 0, h / 2 - lip_v), 0, 0)
    box((-w / 2 + lip_h, -d * 0.55, -h / 2 + lip_v), (w / 2 - lip_h, -d * 0.2, h / 2 - lip_v), 1, 1)
    me = BK.finish_mesh(mb, "label_holder_mesh", bevel=0.0003, sharp_angle=40)
    me.materials.append(mats["brass"])
    me.materials.append(mats["card"])
    col = C.get_collection("Shelf")
    obs = []
    for k in range(5):
        ob = bpy.data.objects.new(f"label_holder.{k:02d}", me)
        if k == 0:
            y, zc = Y_FRONT, (0.08 + Z_BOT) / 2
        else:
            y, zc = Y_FRONT + 0.005, Z_COMP[k] - TB / 2 + sag(0.0, k)
        ob.location = (0.0, y, zc)
        col.objects.link(ob)
        obs.append(ob)
    return obs


# ---------------------------------------------------------------- books
def make_filler_variants(mat, n=40):
    variants = []
    cells = [(i, j) for j in range(MT.FILL_ROWS) for i in range(MT.FILL_COLS)]
    RNG.shuffle(cells)
    for vi in range(n):
        ci, cj = cells[vi] if vi < len(cells) else RNG.choice(cells)
        T = min(0.068, max(0.012, RNG.lognormvariate(math.log(0.031), 0.36)))
        Hh = RNG.choice([RNG.uniform(0.19, 0.25), RNG.uniform(0.22, 0.29), RNG.uniform(0.24, 0.315)])
        D = min(0.255, Hh * RNG.uniform(0.66, 0.80))
        geo = BK.book_geometry(T, D, Hh, MT.fill_layout(ci, cj), RNG, hero=False, n_arc=9,
                               b=0.0024, page_off=RNG.uniform(0.0, 0.5))
        me = BK.finish_mesh(geo["body"], f"fillbook_mesh_{vi:02d}", bevel=0.0005)
        me.materials.append(mat)
        variants.append({"mesh": me, "T": T, "D": D, "H": Hh})
    return variants


class Placer:
    def __init__(self, variants, col):
        self.v = variants
        self.col = col
        self.count = 0
        self.recent = []

    def pick(self, maxT, maxH, used_ok=lambda i: True):
        cand = [i for i, v in enumerate(self.v)
                if v["T"] <= maxT and v["H"] <= maxH and i not in self.recent and used_ok(i)]
        if not cand:
            return None
        i = RNG.choice(cand)
        self.recent = (self.recent + [i])[-9:]
        return i

    def put(self, vi, matrix):
        ob = bpy.data.objects.new(f"fill_book.{self.count:03d}", self.v[vi]["mesh"])
        ob.matrix_world = matrix
        self.col.objects.link(ob)
        self.count += 1
        return ob


def fill_run(P, k, x0, x1, maxH, allow_stack=True):
    z0f = lambda x: Z_COMP[k] + sag(x, k)
    x = x0
    last = None                       # (x_right, H) of last upright
    stacks = 0
    while True:
        room = x1 - x
        if room < 0.012:
            break
        r = RNG.random()
        if allow_stack and stacks == 0 and r < 0.05 and room > 0.32:
            # stack of lying books, largest at the bottom
            ids = [P.pick(0.05, 0.27) for _ in range(RNG.randint(3, 6))]
            ids = sorted([i for i in ids if i is not None], key=lambda i: -P.v[i]["H"])
            zc, wmax = 0.0, 0.0
            for i in ids:
                v = P.v[i]
                if zc + v["T"] > COMP_H - 0.02:
                    break
                yaw = math.radians(RNG.uniform(-3, 3))
                xs = x + RNG.uniform(0.0, 0.012)
                Mx = (Matrix.Translation((xs, Y_FRONT + 0.02 + RNG.uniform(0, 0.01) + v["D"],
                                          z0f(xs + v["H"] / 2) + zc + v["T"] / 2))
                      @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "Y"))
                P.put(i, Mx)
                zc += v["T"]
                wmax = max(wmax, v["H"] + (xs - x))
            x += wmax + RNG.uniform(0.01, 0.03)
            stacks += 1
            last = None
            continue
        if last and r < 0.075 and room > 0.09:
            # leaning book resting on the last upright, then a gap
            i = P.pick(0.04, maxH)
            if i is not None:
                v = P.v[i]
                a = math.radians(RNG.uniform(9, 22))
                xr, Hn = last
                t = min(v["H"], Hn / math.cos(a))
                xb = xr + t * math.sin(a)
                foot = xb + v["T"] * math.cos(a)
                if foot < x1 - 0.002:
                    R = Matrix.Rotation(-a, 4, "Y")
                    pivot = Vector((xb, Y_FRONT + 0.02 + v["D"] + RNG.uniform(0, 0.01), z0f(xb)))
                    org = pivot - (R @ Vector((-v["T"] / 2, 0, 0)))
                    P.put(i, Matrix.Translation(org) @ R)
                    x = foot + RNG.uniform(0.008, 0.05)
                    last = None
                    continue
        if r < 0.11:
            x += RNG.uniform(0.003, 0.02)
            continue
        i = P.pick(room, maxH)
        if i is None:
            break
        v = P.v[i]
        yaw = math.radians(RNG.uniform(-1.2, 1.2))
        spine_y = Y_FRONT + 0.017 + (RNG.uniform(0, 0.006) if RNG.random() < 0.85 else RNG.uniform(0.01, 0.03))
        xc = x + v["T"] / 2
        Mx = Matrix.Translation((xc, spine_y + v["D"], z0f(xc))) @ Matrix.Rotation(yaw, 4, "Z")
        P.put(i, Mx)
        x += v["T"] + RNG.uniform(0.0, 0.002)
        last = (x, v["H"])


HERO_T, HERO_D, HERO_H = 0.046, 0.236, 0.300
HERO_X0 = -0.118


def build_heroes(mat, leaf_mat):
    col = C.get_collection("HeroBooks")
    heroes = []
    for i, (name, hexc) in enumerate(C.HEROES):
        lay = MT.hero_layout(i)
        geo = BK.book_geometry(HERO_T, HERO_D, HERO_H, lay, random.Random(100 + i), hero=True,
                               n_arc=13, bands=MT.HERO_BANDS, b=0.003, page_off=0.1 * i)
        me = BK.finish_mesh(geo["body"], f"book_{name}_mesh", bevel=0.0006)
        me.materials.append(mat)
        body = bpy.data.objects.new(f"book_{name}", me)
        xc = HERO_X0 + HERO_T / 2 + i * (HERO_T + 0.0015)
        body.location = (xc, Y_FRONT + 0.007 + HERO_D, Z_COMP[2] + sag(xc, 2))
        col.objects.link(body)
        cme = BK.finish_mesh(geo["cover"], f"book_{name}_cover_mesh", bevel=0.0006)
        cme.materials.append(mat)
        cov = bpy.data.objects.new(f"book_{name}_cover", cme)
        cov.parent = body
        cov.location = geo["hinge"]
        col.objects.link(cov)
        leaves = []
        for li, lb in enumerate(geo["leaves"]):
            lme = BK.finish_mesh(lb, f"book_{name}_leaf{li + 1}_mesh", sharp_angle=80)
            lme.materials.append(leaf_mat)
            lo = bpy.data.objects.new(f"book_{name}_leaf{li + 1}", lme)
            lo.parent = body
            lo.location = geo["leaf_hinge"]
            col.objects.link(lo)
            leaves.append(lo)
        heroes.append({"name": name, "body": body, "cover": cov, "leaves": leaves})
    return heroes


# ---------------------------------------------------------------- animation
def _ease(p):
    p = min(1.0, max(0.0, p))
    return p * p * (3 - 2 * p)


def _ease_io(p):
    p = min(1.0, max(0.0, p))
    return 0.5 - 0.5 * math.cos(math.pi * p)


def _ease_out_back(p, s=1.25):
    p = min(1.0, max(0.0, p))
    q = p - 1
    return 1 + q * q * ((s + 1) * q + s)


def _seg(f, a, b, fn=_ease_io):
    return fn((f - a) / float(b - a))


def _catmull(keys, f):
    """Catmull-Rom through (frame, value) keys, flat outside."""
    if f <= keys[0][0]:
        return keys[0][1]
    if f >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys) - 1):
        if keys[i][0] <= f <= keys[i + 1][0]:
            break
    p0 = keys[max(0, i - 1)]
    p1, p2 = keys[i], keys[i + 1]
    p3 = keys[min(len(keys) - 1, i + 2)]
    t = (f - p1[0]) / float(p2[0] - p1[0])
    m1 = (p2[1] - p0[1]) / max(1e-6, (p2[0] - p0[0])) * (p2[0] - p1[0]) if i > 0 else 0.0
    m2 = (p3[1] - p1[1]) / max(1e-6, (p3[0] - p1[0])) * (p2[0] - p1[0]) if i + 2 < len(keys) else 0.0
    t2, t3 = t * t, t * t * t
    return ((2 * t3 - 3 * t2 + 1) * p1[1] + (t3 - 2 * t2 + t) * m1
            + (-2 * t3 + 3 * t2) * p2[1] + (t3 - t2) * m2)


# timing table (frames at 24 fps, frame 1 = t 0 s, frame 61 = 2.5 s)
PULL = {
    "slide": (4, 20, 0.18), "forward": (17, 36, 0.17), "lift": (18, 38, 0.05),
    "turn": (22, 40, -90.0), "tilt_keys": [(1, 0.0), (5, 5.0), (12, 6.5), (20, 0.0)],
    "cover": (38, 53, -150.0),
    "leaves": [[(39, 0.0), (47, -95.0), (52, -150.0), (56, -144.0), (61, -146.0)],
               [(40, 0.0), (48, -62.0), (54, -12.0), (57, -19.0), (61, -10.0)],
               [(42, 0.0), (50, -30.0), (55, -3.0), (58, -7.0), (61, -4.5)]],
}


def pull_pose(f, D):
    s = PULL["slide"][2] * _seg(f, *PULL["slide"][:2])
    e = PULL["forward"][2] * _seg(f, *PULL["forward"][:2])
    lft = PULL["lift"][2] * _seg(f, *PULL["lift"][:2])
    phi = math.radians(PULL["turn"][2] * _seg(f, *PULL["turn"][:2]))
    tau = math.radians(_catmull(PULL["tilt_keys"], f))
    c = Vector((0, -D / 2, 0))
    pv = Vector((0, -D, 0))
    M = (Matrix.Translation((0, -(s + e), lft)) @ Matrix.Translation(c) @ Matrix.Rotation(phi, 4, "Z")
         @ Matrix.Translation(-c) @ Matrix.Translation(pv) @ Matrix.Rotation(tau, 4, "X")
         @ Matrix.Translation(-pv))
    return M


def make_pull_action(hero, assign=True):
    """Same rig for every hero: body (slide, turn), cover hinge (open), 3 leaves (flutter).
    One slotted action per hero, named pull_<name>, one slot per object."""
    name = hero["name"]
    body, cov, leaves = hero["body"], hero["cover"], hero["leaves"]
    act = bpy.data.actions.get(f"pull_{name}")
    if act:
        bpy.data.actions.remove(act)
    act = bpy.data.actions.new(f"pull_{name}")
    act.use_fake_user = True
    rest = body.matrix_basis.copy()
    objs = [body, cov] + leaves
    rest_loc = {o.name: o.location.copy() for o in objs}
    from bpy_extras import anim_utils
    for o in objs:
        ad = o.animation_data_create()
        ad.action = act
        slot = act.slots.new(id_type="OBJECT", name=o.name)
        ad.action_slot = slot
    prev = Euler((0, 0, 0))
    for f in range(1, 62):
        M = rest @ pull_pose(f, HERO_D)
        loc, rot, _ = M.decompose()
        body.location = loc
        body.rotation_euler = rot.to_euler("XYZ", prev)
        prev = body.rotation_euler.copy()
        body.keyframe_insert("location", frame=f)
        body.keyframe_insert("rotation_euler", frame=f)
        cov.rotation_euler = (0, 0, math.radians(PULL["cover"][2] * _seg(f, PULL["cover"][0], PULL["cover"][1], _ease_out_back)))
        cov.keyframe_insert("rotation_euler", frame=f)
        for lo, keys in zip(leaves, PULL["leaves"]):
            lo.rotation_euler = (0, 0, math.radians(_catmull(keys, f)))
            lo.keyframe_insert("rotation_euler", frame=f)
    for o in objs:
        cb = anim_utils.action_get_channelbag_for_slot(act, o.animation_data.action_slot)
        for fc in cb.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
        if not assign:
            o.animation_data.action = None
            o.location = rest_loc[o.name]
            o.rotation_euler = (0, 0, 0)
    return act


def clearance_check(hero, neighbours_y=Y_FRONT + 0.017):
    """While the book turns, its back corners must already be in front of the neighbours' spines."""
    worst = None
    rest = hero["body"].matrix_basis.copy()
    for f in range(1, 62):
        M = pull_pose(f, HERO_D)
        ang = abs(M.to_euler().z)
        if ang < math.radians(1.0):
            continue
        for cx in (-HERO_T / 2, HERO_T / 2):
            p = rest @ M @ Vector((cx, 0.0, 0))
            gap = neighbours_y - p.y
            if worst is None or gap < worst[0]:
                worst = (round(gap, 4), f)
    return worst


# ---------------------------------------------------------------- environment
def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def build_environment(mats):
    col = C.get_collection("Environment")

    def plane(name, size, loc, rot, mat):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        ob.location, ob.rotation_euler = loc, rot
        me.materials.append(mat)
        col.objects.link(ob)
        return ob

    def block(name, lo, hi, mat):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector([lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)])
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        me.materials.append(mat)
        col.objects.link(ob)
        return ob

    plane("env_floor", 12, (0, -2, 0), (0, 0, 0), mats["carpet"])
    plane("env_ceiling", 12, (0, -2, 3.0), (math.pi, 0, 0), mats["plaster"])
    plane("env_backwall", 12, (0, 0.176, 1.5), (math.radians(90), 0, 0), mats["plaster"])
    plane("env_rightwall", 12, (3.2, -2, 1.5), (0, math.radians(-90), 0), mats["plaster"])
    # left wall with a window opening (y -2.9..-0.7, z 0.85..2.55)
    xw0, xw1 = -2.75, -2.6
    block("env_leftwall_a", (xw0, -0.7, 0), (xw1, 0.18, 3.0), mats["plaster"])
    block("env_leftwall_b", (xw0, -8, 0), (xw1, -2.9, 3.0), mats["plaster"])
    block("env_leftwall_c", (xw0, -2.9, 0), (xw1, -0.7, 0.85), mats["plaster"])
    block("env_leftwall_d", (xw0, -2.9, 2.55), (xw1, -0.7, 3.0), mats["plaster"])
    block("env_window_mullion_v", (xw0 + 0.04, -1.83, 0.85), (xw0 + 0.10, -1.77, 2.55), mats["paint"])
    block("env_window_mullion_h", (xw0 + 0.04, -2.9, 1.92), (xw0 + 0.10, -0.7, 1.98), mats["paint"])
    block("env_baseboard", (-2.6, 0.155, 0), (3.2, 0.176, 0.09), mats["paint"])
    # lights
    def area(name, loc, rot, size, size_y, energy, color, shape="RECTANGLE"):
        ld = bpy.data.lights.new(name, "AREA")
        ld.shape = shape
        ld.size, ld.size_y = size, size_y
        ld.energy = energy
        ld.color = color
        ob = bpy.data.objects.new(name, ld)
        ob.location = loc
        ob.rotation_euler = rot
        col.objects.link(ob)
        return ob
    area("light_window", (-2.95, -1.8, 1.7), (0, math.radians(-90), math.radians(0)), 1.7, 2.2,
         2600.0, (1.0, 0.95, 0.88))
    ceil = (1.0, 0.74, 0.48)
    for i, (x, y) in enumerate(((0.0, -1.1), (-1.7, -2.6), (1.7, -2.6))):
        area(f"light_ceiling_{i}", (x, y, 2.95), (0, 0, 0), 0.45, 0.45, 45.0, ceil, "DISK")
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.025, 0.022, 0.02, 1)
    bg.inputs["Strength"].default_value = 1.0
    # cameras
    cams = {}
    for name, loc, tgt, lens in (("cam_front", (0, -3.95, 1.12), (0, 0, 1.06), 35),
                                 ("cam_angle", (-1.95, -2.45, 1.5), (0.12, 0, 1.0), 35),
                                 ("cam_book", (0.42, -1.62, 1.36), (-0.13, -0.36, 1.07), 50)):
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_start = 0.05
        ob = bpy.data.objects.new(name, cd)
        ob.location = loc
        look_at(ob, tgt)
        col.objects.link(ob)
        cams[name] = ob
    bpy.context.scene.camera = cams["cam_front"]


def render_settings(sc):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 128
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 2
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = -2.2


def main():
    sc = reset()
    mats = {
        "oak": MT.mat_oak(False), "oak_edge": MT.mat_oak(True),
        "books": MT.mat_filler_books(), "hero": MT.mat_hero(),
        "hero_leaf": MT.mat_hero("hero_leaf", leaf=True), "brass": MT.mat_brass(),
        "card": MT.mat_simple("label_card", (0.80, 0.77, 0.68), 0.7),
        "carpet": MT.mat_carpet(),
        "plaster": MT.mat_simple("env_plaster", (0.36, 0.31, 0.25), 0.9, noise_scale=6.0, bump=0.05),
        "paint": MT.mat_simple("env_paint", (0.30, 0.25, 0.19), 0.45),
    }
    build_shelf(mats)
    build_label_holders(mats)
    variants = make_filler_variants(mats["books"])
    P = Placer(variants, C.get_collection("FillerBooks"))
    for k in range(5):
        if k == 2:
            fill_run(P, k, -X_IN + 0.004, HERO_X0 - 0.006, 0.28, allow_stack=True)
            fill_run(P, k, -HERO_X0 + 0.006, X_IN - 0.004, 0.28, allow_stack=False)
        else:
            fill_run(P, k, -X_IN + 0.004, X_IN - 0.004, 0.33)
    heroes = build_heroes(mats["hero"], mats["hero_leaf"])
    for h in heroes:
        make_pull_action(h, assign=(h["name"] == "support"))
    build_environment(mats)
    render_settings(sc)
    sc.frame_set(1)
    clr = clearance_check(heroes[1])
    tris = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in list(C.get_collection("Shelf").objects) + list(C.get_collection("FillerBooks").objects) + \
            list(C.get_collection("HeroBooks").objects):
        me = o.data
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
    uniq = sum(len(m.loop_triangles) for m in bpy.data.meshes if m.users and not m.name.startswith("env_"))
    bpy.ops.wm.save_as_mainfile(filepath=C.BLEND)
    print("RESULT", {"filler_books": P.count, "variants": len(variants), "tris_total": tris,
                     "tris_unique": uniq, "clearance_min_m_frame": clr})


if __name__ == "__main__":
    main()
