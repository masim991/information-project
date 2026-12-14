# Build the departure-documents still life: folder (skinned opening cover), papers,
# passport, boarding pass, clip, pen, ribbon, desk, departures-hall set, lights, cameras.
# Saves ../documents.blend.  Units: metres, Blender Z-up (glTF export converts to Y-up).
# Folder: closed 0.2225 x 0.31 x 0.012 m, spine on -X, centred on the origin, bottom at z=0.
import bpy, os, math, random, sys
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TEX = os.path.join(ROOT, "textures")
FONTS = "C:/Windows/Fonts/"

# ------------------------------------------------------------------ scene reset
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
for coll in list(bpy.data.collections):
    bpy.data.collections.remove(coll)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"
sc.render.fps = 24
sc.frame_start, sc.frame_end = 0, 36


def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children:
        sc.collection.children.link(c)
    return c


C_ASSET, C_HALL = coll("asset"), coll("hall")


# ------------------------------------------------------------------ materials
def img(name, color=True):
    im = bpy.data.images.load(os.path.join(TEX, name), check_existing=True)
    im.colorspace_settings.name = "sRGB" if color else "Non-Color"
    return im


def mat(name, base=None, col=(0.8, 0.8, 0.8), nrm=None, nrm_str=1.0, rough=0.5, metal=0.0,
        sheen=0.0, coat=0.0, emit=None, emit_str=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (400, 0)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.location = (100, 0)
    nt.links.new(b.outputs[0], out.inputs[0])
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.5
    b.inputs["Coat Weight"].default_value = coat
    if base:
        t = nt.nodes.new("ShaderNodeTexImage"); t.location = (-400, 150); t.name = "BASE"
        t.image = img(base, True)
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
    if nrm:
        t = nt.nodes.new("ShaderNodeTexImage"); t.location = (-400, -200); t.name = "NRM"
        t.image = img(nrm, False)
        n = nt.nodes.new("ShaderNodeNormalMap"); n.location = (-150, -200)
        n.inputs["Strength"].default_value = nrm_str
        nt.links.new(t.outputs[0], n.inputs["Color"])
        nt.links.new(n.outputs[0], b.inputs["Normal"])
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_str
    return m


M = {}
M["cloth"] = mat("cloth_green", "cloth_col.jpg", nrm="cloth_nrm.png", nrm_str=0.8, rough=0.82, sheen=0.12)
M["endpaper"] = mat("endpaper", "endpaper_col.jpg", rough=0.85)
M["label"] = mat("label_paper", "label_col.jpg", rough=0.8)
M["letter"] = mat("paper_letter", "letter_col.jpg", rough=0.78)
M["formA"] = mat("paper_formA", "formA_col.jpg", rough=0.8)
M["formB"] = mat("paper_formB", "formB_col.jpg", rough=0.8)
M["pageedge"] = mat("page_edge", "pageedge_col.jpg", rough=0.9)
M["boarding"] = mat("boarding_pass", "boarding_col.jpg", rough=0.55)
M["passport"] = mat("passport_cover", "passport_col.jpg", nrm="passport_nrm.png", nrm_str=0.6, rough=0.55)
M["gold"] = mat("gold_foil", col=(0.80, 0.58, 0.24), rough=0.28, metal=1.0)
M["pages"] = mat("passport_pages", col=(0.86, 0.84, 0.76), rough=0.85)
M["steel"] = mat("steel_clip", col=(0.78, 0.78, 0.80), rough=0.22, metal=1.0)
M["chrome"] = mat("chrome", col=(0.86, 0.86, 0.88), rough=0.12, metal=1.0)
M["penbody"] = mat("pen_body", col=(0.025, 0.04, 0.09), rough=0.18, coat=0.6)
M["rubber"] = mat("pen_grip", col=(0.02, 0.02, 0.022), rough=0.65)
M["ribbon"] = mat("ribbon_satin", col=(0.16, 0.012, 0.02), rough=0.3, sheen=0.25)
M["desk"] = mat("desk_oak", "desk_col.jpg", nrm="desk_nrm.png", nrm_str=0.15, rough=0.38, coat=0.15)


# ------------------------------------------------------------------ mesh builder
class MB:
    """Accumulates verts / faces / per-loop UVs / material slots, then makes one object."""

    def __init__(self):
        self.v, self.f, self.uv, self.mi, self.mats = [], [], [], [], []

    def slot(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def vert(self, co):
        self.v.append(tuple(co))
        return len(self.v) - 1

    def face(self, idx, uvs, m):
        self.f.append(list(idx)); self.uv.append(list(uvs)); self.mi.append(self.slot(m))

    def build(self, name, collection=C_ASSET, smooth_angle=50):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        uvl = me.uv_layers.new(name="UVMap")
        flat = [uv for fu in self.uv for uv in fu]
        uvl.data.foreach_set("uv", np.array(flat, np.float32).ravel())
        me.polygons.foreach_set("material_index", np.array(self.mi, np.int32))
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.validate(clean_customdata=False)
        me.set_sharp_from_angle(angle=math.radians(smooth_angle))
        ob = bpy.data.objects.new(name, me)
        collection.objects.link(ob)
        return ob


def lines(lo, hi, *groups, edge=(0, 0.0002, 0.0006, 0.0012, 0.002, 0.003)):
    vals = [lo + e for e in edge] + [hi - e for e in edge]
    for g in groups:
        vals += list(g)
    vals = sorted(v for v in vals if lo - 1e-9 <= v <= hi + 1e-9)
    out = []
    for v in vals:
        if not out or v - out[-1] > 2e-5:
            out.append(v)
    out[0], out[-1] = lo, hi
    return np.array(out)


def corner_map(x, y, X0, X1, Y0, Y1, r, corners):
    """Squircle-map grid points in rounded corner zones onto quarter circles."""
    for c in corners:
        cx = X1 - r if "r" in c else X0 + r
        cy = Y1 - r if "t" in c else Y0 + r
        dx, dy = x - cx, y - cy
        if (dx > 0) == ("r" in c) and (dy > 0) == ("t" in c) and abs(dx) > 1e-12 and abs(dy) > 1e-12:
            s = max(abs(dx), abs(dy)) / math.hypot(dx, dy)
            return cx + dx * s, cy + dy * s
    return x, y


def sdf_rr(x, y, X0, X1, Y0, Y1, r, corners):
    """Inside distance to a rectangle with the listed corners rounded (positive inside)."""
    for c in corners:
        cx = X1 - r if "r" in c else X0 + r
        cy = Y1 - r if "t" in c else Y0 + r
        dx, dy = x - cx, y - cy
        if (dx > 0) == ("r" in c) and (dy > 0) == ("t" in c):
            return r - math.hypot(dx, dy)
    return min(x - X0, X1 - x, y - Y0, Y1 - y)


def rim(d, rr):
    if rr <= 0 or d >= rr:
        return 0.0
    t = 1 - max(d, 0) / rr
    return rr * (1 - math.sqrt(max(1 - t * t, 0)))


def slab(mb, xs, ys, ztop, zbot, mat_fn, uv_fn, xform=None, corners=(), r=0.0):
    """Closed slab over a grid. ztop/zbot(x, y); mat_fn(kind, x, y) -> material;
    uv_fn(kind, x, y, z, s) -> (u, v). kind in top/bot/side. xform(co) -> world co."""
    X0, X1, Y0, Y1 = xs[0], xs[-1], ys[0], ys[-1]
    nx, ny = len(xs), len(ys)
    xf = xform or (lambda c: c)
    P = {}
    for i in range(nx):
        for j in range(ny):
            P[i, j] = corner_map(xs[i], ys[j], X0, X1, Y0, Y1, r, corners)
    T, B = {}, {}
    for (i, j), (x, y) in P.items():
        T[i, j] = (x, y, ztop(x, y))
        B[i, j] = (x, y, zbot(x, y))
    TI = {k: mb.vert(xf(v)) for k, v in T.items()}
    BI = {k: mb.vert(xf(v)) for k, v in B.items()}
    for i in range(nx - 1):
        for j in range(ny - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            cx = sum(P[k][0] for k in q) / 4; cy = sum(P[k][1] for k in q) / 4
            m = mat_fn("top", cx, cy)
            mb.face([TI[k] for k in q], [uv_fn("top", *T[k], 0) for k in q], m)
            qb = q[::-1]
            m = mat_fn("bot", cx, cy)
            mb.face([BI[k] for k in qb], [uv_fn("bot", *B[k], 0) for k in qb], m)
    loop = [(i, 0) for i in range(nx)] + [(nx - 1, j) for j in range(1, ny)] + \
           [(i, ny - 1) for i in range(nx - 2, -1, -1)] + [(0, j) for j in range(ny - 2, -1, -1)]
    s = 0.0
    for a, b in zip(loop[:-1], loop[1:]):
        ds = math.hypot(P[b][0] - P[a][0], P[b][1] - P[a][1])
        if ds < 1e-9:
            continue
        cx = (P[a][0] + P[b][0]) / 2; cy = (P[a][1] + P[b][1]) / 2
        m = mat_fn("side", cx, cy)
        mb.face([BI[a], BI[b], TI[b], TI[a]],
                [uv_fn("side", *B[a], s), uv_fn("side", *B[b], s + ds),
                 uv_fn("side", *T[b], s + ds), uv_fn("side", *T[a], s)], m)
        s += ds


CT = 0.0128   # cloth texture tile (m)


def cloth_uv(kind, x, y, z, s):
    if kind == "side":
        return (s / CT, z / CT)
    return (x / CT, y / CT)


# ------------------------------------------------------------------ folder geometry
X0, X1, Y0, Y1 = -0.1125, 0.11, -0.155, 0.155
ZB = 0.0025                      # back board thickness
ZC0, ZC1 = 0.0095, 0.012         # front cover bottom / top (closed)
JL, JR = -0.1102, -0.1040        # cloth joint (hinge groove)
EP = dict(x0=-0.1015, x1=X1 - 0.012, y0=Y0 + 0.012, y1=Y1 - 0.012)    # endpaper area
LX0, LX1, LY0, LY1 = -0.042, 0.048, 0.034, 0.079                       # label
RC, RR = 0.003, 0.0008           # corner radius, rim radius
CORN = ("br", "tr")


def in_ep(x, y):
    return EP["x0"] <= x <= EP["x1"] and EP["y0"] <= y <= EP["y1"]


def ep_lines_x():
    return [EP["x0"] - 2e-4, EP["x0"], EP["x1"], EP["x1"] + 2e-4]


def ep_lines_y():
    return [EP["y0"] - 2e-4, EP["y0"], EP["y1"], EP["y1"] + 2e-4]


def ep_off(x, y):
    """endpaper sits 0.15 mm proud of the cloth turn-in (smooth over 0.2 mm)."""
    d = min(x - EP["x0"], EP["x1"] - x, y - EP["y0"], EP["y1"] - y)
    return 0.00015 * min(max((d + 2e-4) / 2e-4, 0), 1)


# --- case: back board + spine (static)
mb = MB()
xs = lines(X0, X1, ep_lines_x(), np.arange(-0.09, 0.1, 0.02))
ys = lines(Y0, Y1, ep_lines_y(), np.arange(-0.14, 0.15, 0.02))


def case_top(x, y):
    d = sdf_rr(x, y, X0 - 1.0, X1, Y0, Y1, RC, CORN)     # left edge hidden by the spine
    return ZB - rim(d, RR) + ep_off(x, y)


def case_bot(x, y):
    d = sdf_rr(x, y, X0, X1, Y0, Y1, RC, CORN)
    return 0.0 + rim(d, RR)


slab(mb, xs, ys, case_top, case_bot,
     lambda k, x, y: M["endpaper"] if (k == "top" and in_ep(x, y)) else M["cloth"],
     lambda k, x, y, z, s: (x / 0.08, y / 0.08) if (k == "top" and in_ep(x, y)) else cloth_uv(k, x, y, z, s),
     corners=CORN, r=RC)
# spine: slab in local (a = height, y, t = thickness) -> world (x = -0.110 - t, y, z = a)
SH = 0.0098
sa = lines(0.0, SH, [0.005])
spine_x = lambda c: (-0.1100 - c[2], c[1], c[0])
slab(mb, sa, ys, lambda a, y: 0.0025 - rim(min(a, y - Y0, Y1 - y), RR),
     lambda a, y: 0.0, lambda k, x, y: M["cloth"],
     lambda k, a, y, t, s: (s / CT, t / CT) if k == "side" else (a / CT, y / CT), xform=spine_x)
case = mb.build("folder_case")

# --- front cover (skinned)
mb = MB()
xs = lines(X0, X1,
           [X0 + 2e-4, X0 + 6e-4, X0 + 0.0012, -0.1106, JL - 1e-4, JL + 1e-4],
           np.linspace(JL, JR, 8)[1:-1], [JR - 1e-4, JR + 1e-4, -0.1033],
           ep_lines_x(),
           [LX0 - 0.0034, LX0 - 0.003, LX0, LX0 + 2e-4, LX1 - 2e-4, LX1, LX1 + 0.003, LX1 + 0.0034],
           np.arange(-0.09, 0.1, 0.01), edge=(0, 2e-4, 6e-4, 0.0012, 0.002, 0.003))
ys = lines(Y0, Y1, ep_lines_y(),
           [LY0 - 0.0034, LY0 - 0.003, LY0, LY0 + 2e-4, LY1 - 2e-4, LY1, LY1 + 0.003, LY1 + 0.0034],
           np.arange(-0.14, 0.15, 0.015))


def groove(x):
    if JL < x < JR:
        return math.sin(math.pi * (x - JL) / (JR - JL)) ** 2
    return 0.0


def in_label(x, y):
    return LX0 <= x <= LX1 and LY0 <= y <= LY1


def cover_top(x, y):
    d = sdf_rr(x, y, X0, X1, Y0, Y1, RC, CORN)
    z = ZC1 - rim(d, RR) - 0.0011 * groove(x)
    db = min(x - (LX0 - 0.003), (LX1 + 0.003) - x, y - (LY0 - 0.003), (LY1 + 0.003) - y)
    z -= 0.00035 * min(max((db + 4e-4) / 4e-4, 0), 1)                # blind-debossed panel
    if in_label(x + 0, y):
        dl = min(x - LX0, LX1 - x, y - LY0, LY1 - y)
        z += 0.00012 * min(dl / 2e-4, 1)                               # pasted paper label
    return z


def cover_bot(x, y):
    d = sdf_rr(x, y, X0, X1, Y0, Y1, RC, CORN)
    if x < JL:
        return 0.0098
    if x < JR:
        return cover_top(x, y) - 0.0007
    return ZC0 + rim(d, RR) - ep_off(x, y)


def cover_mat(k, x, y):
    if k == "top" and in_label(x, y):
        return M["label"]
    if k == "bot" and in_ep(x, y):
        return M["endpaper"]
    return M["cloth"]


def cover_uv(k, x, y, z, s):
    if k == "top" and in_label(x, y):
        return ((x - LX0) / (LX1 - LX0), (y - LY0) / (LY1 - LY0))
    if k == "bot" and in_ep(x, y):
        return (x / 0.08, y / 0.08)
    return cloth_uv(k, x, y, z, s)


slab(mb, xs, ys, cover_top, cover_bot, cover_mat, cover_uv, corners=CORN, r=RC)
cover = mb.build("folder_cover")


# wear attribute (corners and edges rubbed), used by the Cycles look-dev only
def add_wear(ob, corners_xy, edges):
    me = ob.data
    a = me.attributes.new("wear", "FLOAT", "POINT")
    rng = np.random.default_rng(3)
    vals = []
    for v in me.vertices:
        x, y = v.co.x, v.co.y
        dc = min(math.hypot(x - cx, y - cy) for cx, cy in corners_xy)
        de = min(f(x, y) for f in edges)
        w = 0.95 * math.exp(-dc / 0.005) + 0.22 * math.exp(-de / 0.001)
        vals.append(min(w * rng.uniform(0.7, 1.0), 1.0))
    a.data.foreach_set("value", np.array(vals, np.float32))


for ob in (case, cover):
    add_wear(ob, [(X1, Y0), (X1, Y1), (X0, Y0), (X0, Y1)],
             [lambda x, y: X1 - x, lambda x, y: y - Y0, lambda x, y: Y1 - y, lambda x, y: x - X0 + 0.003])

# ------------------------------------------------------------------ papers
PX0, PX1, PY0, PY1 = -0.1035, 0.1065, -0.1485, 0.1485       # A4 block, nudged off the spine
ZP0, ZP1 = 0.0027, 0.0043
mb = MB()
xs = lines(PX0, PX1, np.arange(-0.08, 0.1, 0.03), edge=(0,))
ys = lines(PY0, PY1, np.arange(-0.12, 0.14, 0.04), edge=(0,))
slab(mb, xs, ys, lambda x, y: ZP1, lambda x, y: ZP0,
     lambda k, x, y: M["pageedge"] if k == "side" else M["formA"],
     lambda k, x, y, z, s: (s / 0.0256, (z - ZP0) / 0.00256) if k == "side" else
     ((x - PX0) / 0.21, (y - PY0) / 0.297))
block = mb.build("paper_block")


def curl(x, y, k_amp):
    u = (x - PX0) / 0.21; v = (y - PY0) / 0.297
    t = max(0.0, (u + v - 1.62) / 0.38)
    wave = 0.00012 * math.sin(u * 7.1 + 1.3) * math.sin(v * 5.3)
    return k_amp * t * t + max(wave, 0)


# paper clip frame (shared by the clip and the bump it makes in the top sheet)
CLIP_O = Vector((-0.066, PY1 + 0.0025, 0))     # world point of clip local origin
CLIP_ROT = math.radians(181.5)                 # local +y points to world -Y (onto the paper)


def clip_local(x, y):
    c, s = math.cos(-CLIP_ROT), math.sin(-CLIP_ROT)
    dx, dy = x - CLIP_O.x, y - CLIP_O.y
    return c * dx - s * dy, s * dx + c * dy


def clip_bump(x, y):
    lx, ly = clip_local(x, y)
    d = max(abs(lx) - 0.0045, ly - 0.0295, -ly - 0.002, 0)
    return 0.00095 * math.exp(-(d / 0.006) ** 2)


SHEETS = [("formB", 0.0006, (0.0012, -0.0008, 0.5)), ("formA", 0.0012, (-0.0009, 0.0011, -0.4)),
          ("formB", 0.0020, (0.0016, 0.0004, 0.7)), ("letter", 0.0034, (0.0004, -0.0003, -0.25))]
sheet_objs = []
for k, (tex, amp, (dx, dy, rot)) in enumerate(SHEETS):
    z0 = 0.0046 + 0.0002 * k
    top = k == len(SHEETS) - 1
    mb = MB()
    cxl = [CLIP_O.x + o for o in (-0.012, -0.008, -0.0045, -0.002, 0, 0.002, 0.0045, 0.008, 0.012)] if top else []
    cyl = [PY1 - o for o in (0.002, 0.006, 0.012, 0.02, 0.028, 0.034, 0.04)] if top else []
    xs = lines(PX0, PX1, np.linspace(PX0, PX1, 15), cxl, edge=(0,))
    ys = lines(PY0, PY1, np.linspace(PY0, PY1, 21), cyl, edge=(0,))
    ca, sa_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pc = Vector(((PX0 + PX1) / 2, (PY0 + PY1) / 2, 0))

    def xf(c, dx=dx, dy=dy, ca=ca, sa_=sa_):
        x, y = c[0] - pc.x, c[1] - pc.y
        wx, wy = pc.x + ca * x - sa_ * y + dx, pc.y + sa_ * x + ca * y + dy
        return (wx, wy, c[2] + curl(wx, wy, amp) + (clip_bump(wx, wy) if top else 0))

    def zt(x, y, z0=z0):
        return z0 + 0.0001

    def zb(x, y, z0=z0):
        return z0

    MARG = (0.995, 0.5)
    slab(mb, xs, ys, zt, zb, lambda kk, x, y, t=tex: M[t],
         lambda kk, x, y, z, s: ((x - PX0) / 0.21, (y - PY0) / 0.297) if kk == "top" else MARG, xform=xf)
    sheet_objs.append(mb.build(f"sheet_{k}_{tex}"))
LETTER_TOP = 0.0046 + 0.0002 * 3 + 0.0001


def letter_surface(x, y):
    return LETTER_TOP + curl(x, y, 0.0034) + clip_bump(x, y)


# ------------------------------------------------------------------ boarding pass
mb = MB()
BW, BH, BT = 0.203, 0.082, 0.00025
BC, BR = Vector((0.002, -0.095, 0)), math.radians(6)
xs = lines(-BW / 2, BW / 2, np.linspace(-BW / 2, BW / 2, 13), edge=(0, 0.002))
ys = lines(-BH / 2, BH / 2, np.linspace(-BH / 2, BH / 2, 5), edge=(0, 0.002))


def bp_x(c):
    x, y = c[0], c[1]
    wx = BC.x + math.cos(BR) * x - math.sin(BR) * y
    wy = BC.y + math.sin(BR) * x + math.cos(BR) * y
    return (wx, wy, letter_surface(wx, wy) + 0.00003 + c[2])


slab(mb, xs, ys, lambda x, y: BT, lambda x, y: 0.0, lambda k, x, y: M["boarding"],
     lambda k, x, y, z, s: ((x + BW / 2) / BW, (y + BH / 2) / BH) if k == "top" else (0.5, 0.97),
     xform=bp_x, corners=("bl", "br", "tl", "tr"), r=0.002)
boarding = mb.build("boarding_pass")

# ------------------------------------------------------------------ passport
mb = MB()
PW, PH = 0.088, 0.125
PPC, PPR = Vector((-0.050, -0.079, 0)), math.radians(-8)
PZ = LETTER_TOP + BT + 0.00005
CV = 0.0005; PG = 0.0026          # cover / page block thickness


def pp_x(c):
    x, y = c[0], c[1]
    return (PPC.x + math.cos(PPR) * x - math.sin(PPR) * y,
            PPC.y + math.sin(PPR) * x + math.cos(PPR) * y, PZ + c[2])


ALL4 = ("bl", "br", "tl", "tr")
pxs = lines(-PW / 2, PW / 2, np.linspace(-PW / 2, PW / 2, 7), edge=(0, 2e-4, 6e-4, 0.0015, 0.003, 0.005))
pys = lines(-PH / 2, PH / 2, np.linspace(-PH / 2, PH / 2, 9), edge=(0, 2e-4, 6e-4, 0.0015, 0.003, 0.005))
for z0, z1 in ((0.0, CV), (CV + PG, 2 * CV + PG)):
    slab(mb, pxs, pys,
         lambda x, y, z1=z1: z1 - rim(sdf_rr(x, y, -PW / 2, PW / 2, -PH / 2, PH / 2, 0.005, ALL4), 0.00025),
         lambda x, y, z0=z0: z0 + rim(sdf_rr(x, y, -PW / 2, PW / 2, -PH / 2, PH / 2, 0.005, ALL4), 0.00025),
         lambda k, x, y: M["passport"],
         lambda k, x, y, z, s: (s / 0.0256, z / 0.0256) if k == "side" else (x / 0.0256, y / 0.0256),
         xform=pp_x, corners=ALL4, r=0.005)
# page block, inset 1.2 mm on head/tail/fore edge
qx0, qx1, qy0, qy1 = -PW / 2 + 0.0008, PW / 2 - 0.0012, -PH / 2 + 0.0012, PH / 2 - 0.0012
qxs = lines(qx0, qx1, np.linspace(qx0, qx1, 6), edge=(0, 0.0015, 0.003, 0.0045))
qys = lines(qy0, qy1, np.linspace(qy0, qy1, 8), edge=(0, 0.0015, 0.003, 0.0045))
slab(mb, qxs, qys, lambda x, y: CV + PG, lambda x, y: CV,
     lambda k, x, y: M["pageedge"] if k == "side" else M["pages"],
     lambda k, x, y, z, s: (s / 0.0256, (z - CV) / 0.00256) if k == "side" else (0.5, 0.5),
     xform=pp_x, corners=ALL4, r=0.0045)
# folded spine: half tube joining the two covers on the left edge
R0, R1 = (2 * CV + PG) / 2, (2 * CV + PG) / 2 - CV
ring = []
for j, yy in enumerate(np.linspace(-PH / 2 + 0.004, PH / 2 - 0.004, 2)):
    row = []
    for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 9):
        for rr in (R0, R1):
            row.append(mb.vert(pp_x((-PW / 2 + 0.0004 + rr * math.cos(a) * 0.6, yy, R0 + rr * math.sin(a)))))
    ring.append(row)
for i in range(8):
    o0, o1 = ring[0][2 * i], ring[0][2 * i + 2]
    p0, p1 = ring[1][2 * i], ring[1][2 * i + 2]
    mb.face([o0, p0, p1, o1], [(0, 0)] * 4, M["passport"])
# gold foil word (font outline -> mesh, 0.04 mm proud)
cu = bpy.data.curves.new("pp_txt", "FONT")
cu.body = "PASSPORT"
cu.font = bpy.data.fonts.load(FONTS + "arialbd.ttf")
cu.size = 0.0068
cu.space_character = 1.35
cu.align_x = "CENTER"
cu.extrude = 0.00002
cu.resolution_u = 4
tob = bpy.data.objects.new("pp_txt", cu)
sc.collection.objects.link(tob)
dg = bpy.context.evaluated_depsgraph_get()
tm = tob.evaluated_get(dg).to_mesh()
base = len(mb.v)
for v in tm.vertices:
    mb.vert(pp_x((v.co.x, v.co.y + 0.030, 2 * CV + PG + 0.00002 + v.co.z)))
for p in tm.polygons:
    mb.face([base + i for i in p.vertices], [(0.5, 0.5)] * len(p.vertices), M["gold"])
tob.evaluated_get(dg).to_mesh_clear()
bpy.data.objects.remove(tob)
passport = mb.build("passport", smooth_angle=40)

# ------------------------------------------------------------------ paper clip (gem)
pts = []


def arc(cx, cy, r, a0, a1, n):
    for a in np.linspace(math.radians(a0), math.radians(a1), n):
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))


mm = 0.001
pts.append((2.75 * mm, 6 * mm))
arc(0, 26 * mm, 2.75 * mm, 0, 180, 14)             # inner loop top
arc(0.625 * mm, 3 * mm, 3.375 * mm, 180, 360, 16)   # bottom bend (outside the paper edge)
arc(0, 28.5 * mm, 4 * mm, 0, 180, 16)              # outer loop top
pts.append((-4 * mm, 10 * mm))
# densify straight legs
dense = []
for a, b in zip(pts[:-1], pts[1:]):
    n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.002))
    for t in np.linspace(0, 1, n, endpoint=False):
        dense.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
dense.append(pts[-1])
WR = 0.00045
bend_i0 = 1 + 14                     # index where the bottom bend starts in pts
# z: inner loop under the letter (in the bump), outer loop on top; switch across the bend


def clip_z(lx, ly, idx_frac):
    zin = LETTER_TOP - 0.0001 - 0.0002 + WR + 0.00002
    zout = LETTER_TOP + 0.00095 + WR + 0.00003
    return zin + (zout - zin) * idx_frac


# param along path: frac 0 before bend, 1 after, smooth across bend (by arclength)
L = [0.0]
for a, b in zip(dense[:-1], dense[1:]):
    L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
bend_s0 = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(bend_i0))
bend_s1 = bend_s0 + math.pi * 3.375 * mm
cc, ss = math.cos(CLIP_ROT), math.sin(CLIP_ROT)
path = []
for (lx, ly), s in zip(dense, L):
    f = min(max((s - bend_s0) / (bend_s1 - bend_s0), 0), 1)
    f = f * f * (3 - 2 * f)
    wx = CLIP_O.x + cc * lx - ss * ly
    wy = CLIP_O.y + ss * lx + cc * ly
    path.append(Vector((wx, wy, clip_z(lx, ly, f))))
mb = MB()
NS = 8
rings = []
for i, p in enumerate(path):
    tng = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
    side = tng.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(tng).normalized()
    rings.append([mb.vert(p + WR * (math.cos(a) * side + math.sin(a) * up))
                  for a in np.linspace(0, 2 * math.pi, NS, endpoint=False)])
for i in range(len(rings) - 1):
    for k in range(NS):
        a, b = rings[i][k], rings[i][(k + 1) % NS]
        c, d = rings[i + 1][(k + 1) % NS], rings[i + 1][k]
        mb.face([a, b, c, d], [(0, 0)] * 4, M["steel"])
for rr, rev in ((rings[0], True), (rings[-1], False)):
    mb.face(rr[::-1] if rev else rr, [(0, 0)] * NS, M["steel"])
clip = mb.build("paper_clip", smooth_angle=80)

# ------------------------------------------------------------------ ribbon bookmark
rp = [(-0.085, -0.120, 0.00445), (-0.085, -0.1485, 0.00445), (-0.0851, -0.1515, 0.0040),
      (-0.0850, -0.1545, 0.0031), (-0.0846, -0.1572, 0.0012), (-0.0840, -0.1610, 0.00025),
      (-0.0825, -0.1700, 0.00016), (-0.0790, -0.1850, 0.00016), (-0.0740, -0.2000, 0.00016),
      (-0.0712, -0.2130, 0.00016)]
rp = [Vector(p) for p in rp]
mb = MB()
RW, RT = 0.0035, 0.0001
rows = []
for i, p in enumerate(rp):
    tng = (rp[min(i + 1, len(rp) - 1)] - rp[max(i - 1, 0)]).normalized()
    side = tng.cross(Vector((0, 0, 1))).normalized()
    nrm = side.cross(tng).normalized()
    back = -0.006 if i == len(rp) - 1 else 0.0
    row = []
    for sgn, f in ((-1, 0.0), (0, back), (1, 0.0)):
        c = p + side * sgn * RW + tng * f
        row.append((mb.vert(c + nrm * RT), mb.vert(c - nrm * RT)))
    rows.append(row)
for i in range(len(rows) - 1):
    for k in range(2):
        t0, t1 = rows[i][k], rows[i][k + 1]
        u0, u1 = rows[i + 1][k], rows[i + 1][k + 1]
        mb.face([t0[0], t1[0], u1[0], u0[0]], [(0, 0)] * 4, M["ribbon"])
        mb.face([u0[1], u1[1], t1[1], t0[1]], [(0, 0)] * 4, M["ribbon"])
    for k in (0, 2):
        a, b = rows[i][k], rows[i + 1][k]
        q = [a[0], b[0], b[1], a[1]] if k == 0 else [a[1], b[1], b[0], a[0]]
        mb.face(q, [(0, 0)] * 4, M["ribbon"])
ribbon = mb.build("ribbon", smooth_angle=60)

# ------------------------------------------------------------------ ballpoint pen (lathe)
prof = [(0, 0), (0.35, 0.1), (0.5, 0.6), (1.0, 1.5), (1.3, 2.2), (2.6, 8), (3.4, 14), (3.6, 14.2),
        (3.9, 15), (4.0, 22), (4.05, 32), (4.4, 33), (4.8, 34), (4.8, 70), (4.8, 118), (4.6, 124),
        (4.2, 127), (3.0, 127.5), (2.6, 128), (2.6, 134), (2.3, 135.5), (1.2, 136.3), (0, 136.5)]


def pen_mat(z):
    if z < 14.1 or z > 127.4:
        return M["chrome"]
    if z < 33:
        return M["rubber"]
    return M["penbody"]


PEN_O, PEN_YAW = Vector((0.172, -0.018, 0.0048)), math.radians(-84)


def pen_x(c):  # local: lathe axis = local z (tip at 0), clip at local +y -> world +Z
    z = c[2] * 1.0
    ax = Vector((math.cos(PEN_YAW), math.sin(PEN_YAW), 0))     # pen axis direction (tip side)
    wup = Vector((0, 0, 1))
    side = ax.cross(wup)
    p = PEN_O + ax * (0.068 - z) + wup * c[1] + side * c[0]
    return tuple(p)


mb = MB()
NSEG = 28
rings = []
for r, z in prof:
    r *= mm; z *= mm
    if r < 1e-9:
        rings.append([mb.vert(pen_x((0, 0, z)))])
    else:
        rings.append([mb.vert(pen_x((r * math.cos(a), r * math.sin(a), z)))
                      for a in np.linspace(0, 2 * math.pi, NSEG, endpoint=False)])
for i in range(len(rings) - 1):
    A, B = rings[i], rings[i + 1]
    zc = (prof[i][1] + prof[i + 1][1]) / 2
    m = pen_mat(zc)
    if len(A) == 1:
        for k in range(NSEG):
            mb.face([A[0], B[(k + 1) % NSEG], B[k]], [(0, 0)] * 3, m)
    elif len(B) == 1:
        for k in range(NSEG):
            mb.face([A[k], A[(k + 1) % NSEG], B[0]], [(0, 0)] * 3, m)
    else:
        for k in range(NSEG):
            mb.face([A[k], A[(k + 1) % NSEG], B[(k + 1) % NSEG], B[k]], [(0, 0)] * 4, m)
# pocket clip: thin strip along +y side, from z=92 to 126 mm, joined to the cap at the top
cl = mb


def clip_pt(z, r_out):
    return (0.0, r_out, z)


zs = np.linspace(92, 126, 9) * mm
for i in range(len(zs) - 1):
    pass
cxs = lines(92 * mm, 126.5 * mm, list(np.linspace(92 * mm, 126.5 * mm, 9)), edge=(0, 0.0015))
cys = np.array([-1.4 * mm, 1.4 * mm])


def clip_r(z):  # radial distance of the clip's inner face
    base = 5.0 * mm + 0.4 * mm * max(0, (110 * mm - z) / (18 * mm)) ** 2 * 0 + 0.2 * mm
    if z > 122 * mm:
        base -= (z - 122 * mm) / (4.5 * mm) * 0.6 * mm
    if z < 94 * mm:
        base -= (94 * mm - z) / (2 * mm) * 0.25 * mm
    return base


slab(cl, cxs, cys, lambda z, w: clip_r(z) + 0.6 * mm, lambda z, w: clip_r(z),
     lambda k, x, y: M["chrome"], lambda k, x, y, z, s: (0, 0),
     xform=lambda c: pen_x((c[1], c[2], c[0])))
pen = mb.build("pen", smooth_angle=35)

# ------------------------------------------------------------------ desk top
mb = MB()
DX0, DX1, DY0, DY1, DT = -0.62, 0.78, -0.30, 0.50, 0.03
dxs = lines(DX0, DX1, np.linspace(DX0, DX1, 8), edge=(0, 5e-4, 0.0015, 0.003, 0.008, 0.02))
dys = lines(DY0, DY1, np.linspace(DY0, DY1, 5), edge=(0, 5e-4, 0.0015, 0.003, 0.008, 0.02))
D4 = ("bl", "br", "tl", "tr")
slab(mb, dxs, dys,
     lambda x, y: 0.0 - rim(sdf_rr(x, y, DX0, DX1, DY0, DY1, 0.02, D4), 0.003),
     lambda x, y: -DT + rim(sdf_rr(x, y, DX0, DX1, DY0, DY1, 0.02, D4), 0.002),
     lambda k, x, y: M["desk"],
     lambda k, x, y, z, s: ((x - DX0) / 1.4, (y - DY0) / 0.8) if k != "side" else
     ((s % 1.4) / 1.4, 0.5 + z * 2),
     corners=D4, r=0.02)
desk = mb.build("desk", smooth_angle=40)

# ------------------------------------------------------------------ armature + skin
arm_d = bpy.data.armatures.new("folder_rig")
arm = bpy.data.objects.new("folder_rig", arm_d)
C_ASSET.objects.link(arm)
bpy.context.view_layer.objects.active = arm
for o in bpy.context.view_layer.objects:
    o.select_set(False)
arm.select_set(True)
HZ = 0.0106
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_d.edit_bones
root = eb.new("root"); root.head = (X0, 0, 0); root.tail = (X0, 0, 0.012)
chain = [("j0", -0.1100, -0.1080), ("j1", -0.1080, -0.1060), ("j2", -0.1060, -0.1040),
         ("board_a", -0.1040, 0.0), ("board_b", 0.0, 0.11)]
prev = root
for n, h, t in chain:
    b = eb.new(n); b.head = (h, 0, HZ); b.tail = (t, 0, HZ); b.roll = 0
    b.parent = prev
    b.use_connect = prev is not root
    prev = b
bpy.ops.object.mode_set(mode="OBJECT")

knots = [(-0.1112, "root"), (-0.1092, "j0"), (-0.1072, "j1"), (-0.1052, "j2"), (-0.1037, "board_a"),
         (-0.030, "board_a"), (0.050, "board_b")]
for n in ["root"] + [c[0] for c in chain]:
    cover.vertex_groups.new(name=n)
for v in cover.data.vertices:
    x = v.co.x
    w = {}
    if x <= knots[0][0]:
        w[knots[0][1]] = 1.0
    elif x >= knots[-1][0]:
        w[knots[-1][1]] = 1.0
    else:
        for (xa, na), (xb, nb) in zip(knots[:-1], knots[1:]):
            if xa <= x <= xb:
                t = (x - xa) / (xb - xa)
                t = t * t * (3 - 2 * t)
                w[na] = w.get(na, 0) + 1 - t
                w[nb] = w.get(nb, 0) + t
                break
    for n, val in w.items():
        if val > 1e-4:
            cover.vertex_groups[n].add([v.index], val, "REPLACE")
cover.parent = arm
mod = cover.modifiers.new("Armature", "ARMATURE")
mod.object = arm

# animation: cover opens 0 -> 165 deg over frames 0..36 (1.5 s at 24 fps)
for pb in arm.pose.bones:
    pb.rotation_mode = "XYZ"


def smoother(t):
    t = min(max(t, 0), 1)
    return t * t * t * (t * (t * 6 - 15) + 10)


def total_deg(t):
    s = min(max((t - 0.72) / 0.28, 0), 1)
    return 165.0 * (smoother(t) + 0.022 * math.sin(math.pi * s))


def flex_deg(t):     # board lags behind the joint while it swings, then settles
    s = min(max((t - 0.80) / 0.20, 0), 1)
    return -6.5 * math.sin(math.pi * t) ** 2 * (1 - 0.4 * t) + 2.0 * math.sin(math.pi * s)


SHARE = {"j0": 0.30, "j1": 0.32, "j2": 0.30, "board_a": 0.08}
for f in range(0, 37):
    t = f / 36
    tot = total_deg(t)
    lead = 4.0 * math.sin(math.pi * t)        # cloth joint leads a little: board flexes near spine
    for n, sh in SHARE.items():
        ang = tot * sh + (lead * (1 if n == "j0" else -0.5 if n in ("j1", "j2") else 0))
        pb = arm.pose.bones[n]
        pb.rotation_euler = (math.radians(ang), 0, 0)
        pb.keyframe_insert("rotation_euler", index=0, frame=f)
    pb = arm.pose.bones["board_b"]
    pb.rotation_euler = (math.radians(flex_deg(t)), 0, 0)
    pb.keyframe_insert("rotation_euler", index=0, frame=f)
act = arm.animation_data.action
act.name = "open"
from bpy_extras import anim_utils
cb = anim_utils.action_get_channelbag_for_slot(act, arm.animation_data.action_slot)
for fc in cb.fcurves:
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR"
# sanity: cover tip direction at frames 0, 18, 36
for f in (0, 18, 36):
    sc.frame_set(f)
    tip = arm.matrix_world @ arm.pose.bones["board_b"].tail
    print(f"TIP f{f}", tuple(round(c, 4) for c in tip))
sc.frame_set(0)

# ------------------------------------------------------------------ departures hall (render only)
mh = {}
mh["floor"] = mat("hall_floor", col=(0.55, 0.55, 0.53), rough=0.22)
mh["wall"] = mat("hall_wall", col=(0.78, 0.78, 0.76), rough=0.6)
mh["frame"] = mat("hall_mullion", col=(0.18, 0.19, 0.2), rough=0.35, metal=0.8)
mh["sky"] = mat("hall_sky", col=(0, 0, 0), emit=(0.85, 0.92, 1.0), emit_str=1.5)
mh["tube"] = mat("hall_fluoro", col=(1, 1, 1), emit=(0.86, 0.93, 1.0), emit_str=5.0)
mh["board"] = mat("hall_board", col=(0.02, 0.02, 0.025), rough=0.3)
mh["amber"] = mat("hall_board_text", col=(0, 0, 0), emit=(1.0, 0.72, 0.25), emit_str=6.0)
mh["metal"] = mat("hall_metal", col=(0.6, 0.6, 0.62), rough=0.3, metal=1.0)
mh["seat"] = mat("hall_seat", col=(0.12, 0.2, 0.32), rough=0.45)
mb = MB()


def box(x0, x1, y0, y1, z0, z1, m):
    slab(mb, np.array([x0, x1]), np.array([y0, y1]), lambda x, y: z1, lambda x, y: z0,
         lambda k, x, y: m, lambda k, x, y, z, s: (0, 0))


FZ = -0.74
box(-12, 9, -14, 16, FZ - 0.1, FZ, mh["floor"])                        # floor
box(-12, 9, 15.8, 16, FZ, 4.6, mh["wall"])                             # far wall
box(-12, -11.8, -14, 16, FZ, 4.6, mh["wall"])                          # left wall
box(-12, 9, -14, 16, 4.6, 4.8, mh["wall"])                             # ceiling
for yy in np.arange(-14, 16.1, 1.6):                                   # glass curtain wall mullions
    box(4.0, 4.12, yy - 0.05, yy + 0.05, FZ, 4.6, mh["frame"])
for zz in (FZ + 0.05, 1.6, 3.2):
    box(4.0, 4.12, -14, 16, zz, zz + 0.08, mh["frame"])
box(12, 12.2, -30, 30, -3, 12, mh["sky"])                              # bright exterior
for xx in np.arange(-10, 4, 2.2):                                      # fluorescent strips
    for yy in np.arange(-12, 15, 3.0):
        box(xx - 0.08, xx + 0.08, yy - 0.7, yy + 0.7, 4.52, 4.6, mh["tube"])
for cx_, cy_ in ((-3.5, 4.0), (-3.5, -5.0), (1.5, 8.0), (-8, 9), (1.5, -9)):   # columns
    box(cx_ - 0.35, cx_ + 0.35, cy_ - 0.35, cy_ + 0.35, FZ, 4.6, mh["wall"])
box(-6.5, -1.0, 15.6, 15.8, 1.2, 3.2, mh["board"])                    # departures board
for r_ in range(8):
    zz = 2.95 - r_ * 0.22
    x_ = -6.3
    rng = random.Random(r_)
    for seg in range(6):
        w_ = rng.uniform(0.25, 0.9)
        box(x_, x_ + w_, 15.55, 15.6, zz, zz + 0.1, mh["amber"])
        x_ += w_ + 0.12
for row_y in (6.0, 7.5, -6.5):                                         # bench rows
    for k in range(6):
        bx = -7 + k * 0.62
        box(bx, bx + 0.55, row_y, row_y + 0.5, FZ + 0.42, FZ + 0.47, mh["seat"])
        box(bx, bx + 0.55, row_y + 0.45, row_y + 0.5, FZ + 0.47, FZ + 0.9, mh["seat"])
    box(-7, -7 + 6 * 0.62, row_y + 0.2, row_y + 0.3, FZ, FZ + 0.42, mh["metal"])
for lx, ly in ((DX0 + 0.05, DY0 + 0.05), (DX1 - 0.05, DY0 + 0.05), (DX0 + 0.05, DY1 - 0.05), (DX1 - 0.05, DY1 - 0.05)):
    box(lx - 0.02, lx + 0.02, ly - 0.02, ly + 0.02, FZ, -DT, mh["metal"])   # desk legs
hall = mb.build("hall_set", C_HALL, smooth_angle=30)

# lights
def light(name, kind, loc, rot, energy, color, size=(1, 1), angle=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.shape = "RECTANGLE"; ld.size, ld.size_y = size
    if kind == "SUN" and angle:
        ld.angle = math.radians(angle)
    ob = bpy.data.objects.new(name, ld)
    C_HALL.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def aim(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


win = light("window_soft", "AREA", (2.2, -0.4, 1.3), (0, 0, 0), 120, (1.0, 0.98, 0.95), (3.0, 2.4))
aim(win, (0, 0, 0))
sun = light("sun", "SUN", (0, 0, 5), (0, 0, 0), 0.6, (1.0, 0.95, 0.86), angle=3.0)
sun.rotation_euler = Vector((1.0, -0.25, 0.55)).normalized().to_track_quat("Z", "Y").to_euler()
for i, (xx, yy) in enumerate(((-0.6, -0.3), (0.6, -0.3), (-0.6, 0.9), (0.6, 0.9))):
    o = light(f"fluoro_{i}", "AREA", (xx, yy, 3.6), (0, 0, 0), 22, (0.85, 0.92, 1.0), (0.2, 1.4))
w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
sc.world = w
w.use_nodes = True
bgn = w.node_tree.nodes.get("Background")
bgn.inputs[0].default_value = (0.6, 0.68, 0.8, 1)
bgn.inputs[1].default_value = 0.07


# cameras
def cam(name, loc, target, lens, fstop=None, focus=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.01
    ob = bpy.data.objects.new(name, cd)
    C_HALL.objects.link(ob)
    ob.location = loc
    aim(ob, target)
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus or (Vector(target) - Vector(loc)).length
    return ob


cam("cam_closed", (0.36, -0.58, 0.34), (0.0, 0.0, 0.004), 50, 4.0)
cam("cam_half", (0.30, -0.62, 0.40), (-0.06, 0.0, 0.05), 45, 4.5)
e = math.radians(55)
tgt = Vector((-0.075, -0.01, 0.0))
cam("cam_top", tuple(tgt + 0.86 * Vector((0, -math.cos(e), math.sin(e)))), tuple(tgt), 38, 5.6)
cam("cam_macro", (0.02, -0.33, 0.075), (-0.098, -0.150, 0.008), 60, 5.6)
sc.camera = bpy.data.objects["cam_closed"]

# render defaults
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 128
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.cycles.sample_clamp_indirect = 6
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "documents.blend"))
dg = bpy.context.evaluated_depsgraph_get()
tot = 0
for ob in C_ASSET.objects:
    if ob.type == "MESH":
        m = ob.evaluated_get(dg).to_mesh(); m.calc_loop_triangles()
        print("TRIS", ob.name, len(m.loop_triangles)); tot += len(m.loop_triangles)
        ob.evaluated_get(dg).to_mesh_clear()
print("TRIS_TOTAL", tot)
print("BUILD_DONE")
