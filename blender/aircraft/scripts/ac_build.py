"""Procedural airliner geometry (run inside Blender 5.2).

Builds every part as plain meshes with hand-set UVs, so the textures drawn by
ac_textures.py (in UV space = surface parameter space) line up exactly.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import ac_params as P  # noqa: E402

COLL = "Aircraft"
TAG = "ac_part"


# ------------------------------------------------------------------ mesh helpers
class MeshData:
    """Accumulates verts / faces / per-corner UVs / material indices."""

    def __init__(self):
        self.v = []
        self.f = []
        self.uv = []
        self.mi = []

    def add_vert(self, p):
        self.v.append(tuple(float(c) for c in p))
        return len(self.v) - 1

    def add_face(self, idx, uvs, mat=0):
        self.f.append(tuple(idx))
        self.uv.append(tuple(uvs))
        self.mi.append(mat)

    def merge(self, other, mat_offset=0):
        off = len(self.v)
        self.v += other.v
        for f, uv, m in zip(other.f, other.uv, other.mi):
            self.f.append(tuple(i + off for i in f))
            self.uv.append(uv)
            self.mi.append(m + mat_offset)

    def transform(self, fn):
        self.v = [tuple(fn(Vector(p))) for p in self.v]

    def mirror_x(self):
        self.v = [(-x, y, z) for (x, y, z) in self.v]
        self.f = [tuple(reversed(f)) for f in self.f]
        self.uv = [tuple(reversed(u)) for u in self.uv]

    def flip(self):
        self.f = [tuple(reversed(f)) for f in self.f]
        self.uv = [tuple(reversed(u)) for u in self.uv]

    def signed_volume(self):
        V = np.array(self.v)
        vol = 0.0
        for f in self.f:
            p0 = V[f[0]]
            for a, b in zip(f[1:-1], f[2:]):
                vol += np.dot(p0, np.cross(V[a], V[b])) / 6.0
        return vol


def loft(rings, closed=True, uv_fn=None, cap_start=False, cap_end=False,
         pole_start=None, pole_end=None, mat_fn=None):
    """rings: (n, m, 3). uv_fn(fi, fk, i, k) -> (u, v) for the corner (i, k) of the face
    whose first ring/column is (fi, fk); k may equal m on the wrap so seams can be handled."""
    rings = np.asarray(rings, dtype=float)
    n, m = rings.shape[:2]
    md = MeshData()
    idx = [[md.add_vert(rings[i, k]) for k in range(m)] for i in range(n)]
    uvf = uv_fn or (lambda fi, fk, i, k: (i / max(n - 1, 1), k / m))
    matf = mat_fn or (lambda fi, fk: 0)
    kmax = m if closed else m - 1
    for i in range(n - 1):
        for k in range(kmax):
            k1 = k + 1
            corners = [(i, k), (i + 1, k), (i + 1, k1), (i, k1)]
            vid = [idx[a][b % m] for a, b in corners]
            md.add_face(vid, [uvf(i, k, a, b) for a, b in corners], matf(i, k))
    for which, pole, cap in ((0, pole_start, cap_start), (n - 1, pole_end, cap_end)):
        if pole is None and not cap:
            continue
        c = np.asarray(pole) if pole is not None else rings[which].mean(axis=0)
        ci = md.add_vert(c)
        fi = 0 if which == 0 else n - 2
        for k in range(kmax):
            k1 = k + 1
            a, b = idx[which][k], idx[which][k1 % m]
            uva, uvb = uvf(fi, k, which, k), uvf(fi, k, which, k1)
            uvc = ((uva[0] + uvb[0]) / 2, (uva[1] + uvb[1]) / 2)
            # winding must oppose the neighbouring quad's traversal of the shared edge
            if which == 0:
                md.add_face([a, b, ci], [uva, uvb, uvc], matf(fi, k))
            else:
                md.add_face([b, a, ci], [uvb, uva, uvc], matf(fi, k))
    return md


def lathe(profile, O, A, B1, B2, nseg=64, u0=0.0, u1=1.0, mat_fn=None, phase=0.0):
    """Revolve profile [(a, r), ...] about axis O + a*A. UV: u = profile length param in
    [u0, u1], v = angle / 2pi. Points with r == 0 at the ends become poles. Faces are
    oriented so the normal is the left normal of the profile direction, (-dr, da)."""
    O, A, B1, B2 = (np.asarray(x, dtype=float) for x in (O, A, B1, B2))
    prof = list(profile)
    pole_s = pole_e = None
    if prof[0][1] < 1e-6:
        pole_s = O + prof[0][0] * A
        prof = prof[1:]
    if prof[-1][1] < 1e-6:
        pole_e = O + prof[-1][0] * A
        prof = prof[:-1]
    full = ([profile[0]] if pole_s is not None else []) + prof + \
           ([profile[-1]] if pole_e is not None else [])
    seg = [0.0]
    for p, q in zip(full[:-1], full[1:]):
        seg.append(seg[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    tpar = [u0 + (u1 - u0) * s / seg[-1] for s in seg]
    if pole_s is not None:
        tpar = tpar[1:]
    tpar_rings = tpar[:len(prof)]
    phis = [phase + 2 * math.pi * j / nseg for j in range(nseg)]
    rings = []
    for a, r in prof:
        rings.append([O + a * A + r * (math.cos(f) * B1 + math.sin(f) * B2) for f in phis])

    def uv_fn(fi, fk, i, k):
        return (tpar_rings[i], k / nseg)

    md = loft(rings, closed=True, uv_fn=uv_fn, pole_start=pole_s, pole_end=pole_e,
              mat_fn=mat_fn)
    # orientation test on the first ring segment
    (a0, r0), (a1, r1) = prof[0], prof[1]
    da, dr = a1 - a0, r1 - r0
    radial = B1
    want = -dr * A + da * radial
    f = md.f[0]
    V = [np.array(md.v[i]) for i in f]
    nrm = np.cross(V[1] - V[0], V[2] - V[0])
    if np.dot(nrm, want) < 0:
        md.flip()
    return md


def cylinder(p0, p1, r, n=16, cap=True, mat=0):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    A = p1 - p0
    L = np.linalg.norm(A)
    A /= L
    tmp = np.array([0, 0, 1.0]) if abs(A[2]) < 0.9 else np.array([1.0, 0, 0])
    B1 = np.cross(A, tmp)
    B1 /= np.linalg.norm(B1)
    B2 = np.cross(A, B1)
    prof = ([(0.0, 0.0)] if cap else []) + [(0.0, r), (L, r)] + ([(L, 0.0)] if cap else [])
    return lathe(prof, p0, A, B1, B2, nseg=n, mat_fn=lambda fi, fk: mat)


def box(center, size, mat=0, rot_z=0.0):
    c = np.asarray(center, float)
    sx, sy, sz = (s / 2 for s in size)
    pts = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
           (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    cz, sz_ = math.cos(rot_z), math.sin(rot_z)
    md = MeshData()
    for x, y, z in pts:
        md.add_vert(c + np.array([x * cz - y * sz_, x * sz_ + y * cz, z]))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        md.add_face(f, [(0.5, 0.5)] * 4, mat)
    return md


def to_object(md, name, mats=(), sharp_angle=50.0, parent=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(md.v, [], md.f)
    uvl = me.uv_layers.new(name="UVMap")
    flat = [c for uvs in md.uv for uv in uvs for c in uv]
    uvl.data.foreach_set("uv", flat)
    me.polygons.foreach_set("material_index", md.mi)
    me.validate(clean_customdata=False)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    for f in bm.faces:
        f.smooth = smooth
    thr = math.radians(sharp_angle)
    for e in bm.edges:
        if len(e.link_faces) == 2:
            try:
                e.smooth = e.calc_face_angle() < thr
            except ValueError:
                e.smooth = True
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob[TAG] = 1
    coll = bpy.data.collections[COLL]
    coll.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def placeholder(name, rgb, metal=0.0, rough=0.4):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1.0)
    return m


# ------------------------------------------------------------------ fuselage
N_FUS = 64


def fus_uv(s, phi):
    """Fuselage texture layout: two strips (front half on top), mirrored left/right.
    u along the length, v from bottom (low) to top (high) inside the strip."""
    half = P.L / 2
    if s <= half + 1e-9:
        u = 0.005 + 0.99 * s / half
        v = 0.51 + 0.48 * (1 - phi / math.pi)
    else:
        u = 0.005 + 0.99 * (s - half) / half
        v = 0.01 + 0.48 * (1 - phi / math.pi)
    return u, v


def build_fuselage(mat):
    st = P.fus_stations()
    st = st[1:]                                         # s = 0 is the pole
    phis = 2 * math.pi * np.arange(N_FUS) / N_FUS
    rings = []
    for s in st:
        x, z = P.fus_point(np.full(N_FUS, s), phis)
        y = np.full(N_FUS, P.y_of(s))
        rings.append(np.stack([x, y, z], axis=1))
    half_i = int(np.argmin(abs(st - P.L / 2)))

    def uv_fn(fi, fk, i, k):
        s = st[i]
        phi = 2 * math.pi * k / N_FUS
        phi = phi if phi <= math.pi else 2 * math.pi - phi
        if fi < half_i:
            s = min(s, P.L / 2)
        else:
            s = max(s, P.L / 2 + 1e-6)
        return fus_uv(s, phi)

    # APU exhaust end: close with a pole recessed into the cone (covered by the pipe)
    md = loft(rings, uv_fn=uv_fn, pole_start=(0.0, P.y_of(0.0), P.Z_TIP),
              pole_end=(0.0, P.y_of(P.L - 0.25), 0.5 * (P.Z_TAIL_TOP + P.Z_TAIL_BOT)))
    if md.signed_volume() < 0:
        md.flip()
    return to_object(md, "fuselage", [mat], sharp_angle=60)


# ------------------------------------------------------------------ lifting surfaces
def airfoil_ring(n=28):
    """Ring of (xi, side) samples: k=0 TE, 1..n upper TE->LE, n+1..2n-1 lower LE->TE."""
    xi = (1 - np.cos(np.pi * np.arange(n + 1) / n)) / 2           # 0 (LE) .. 1 (TE)
    ring = [(1.0, 0)]
    for k in range(1, n + 1):
        ring.append((xi[n - k], +1))
    for k in range(n + 1, 2 * n):
        ring.append((xi[k - n], -1))
    return ring


def thickness(xi, tc):
    return 5 * tc * (0.2969 * np.sqrt(xi) - 0.1260 * xi - 0.3516 * xi ** 2
                     + 0.2843 * xi ** 3 - 0.1036 * xi ** 4)


def section_point(st, xi, side):
    x, z, tx, tz = st["x"], st["z"], st["tx"], st["tz"]
    c, a = st["chord"], math.radians(st["twist"])
    T = np.array([tx, 0.0, tz])
    U = np.array([-tz, 0.0, tx])
    Y = np.array([0.0, 1.0, 0.0])
    D = -math.cos(a) * Y - math.sin(a) * U
    N = math.cos(a) * U - math.sin(a) * Y
    camber = st["camber"] * 4 * xi * (1 - xi)
    yc = camber + side * thickness(xi, st["tc"]) if side else camber
    qc = np.array([x, P.y_of(st["s_le"] + 0.25 * c), z])
    return qc + (xi - 0.25) * c * D + yc * c * N


def surface_uv(eta, xi, upper, u0=0.005, u1=0.995):
    u = u0 + (u1 - u0) * eta
    v = 0.505 + 0.49 * xi if upper else 0.495 - 0.49 * xi
    return u, v


def build_surface(spine, name, mats, n=28, u0=0.005, u1=0.995, mirror=False,
                  cap_start=True, cap_end=True):
    ring = airfoil_ring(n)
    m = len(ring)
    rings = [[section_point(st, xi, side) for (xi, side) in ring] for st in spine]
    # eta = normalised spine length
    pts = np.array([[st["x"], st["z"]] for st in spine])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    eta = d / d[-1]

    def uv_fn(fi, fk, i, k):
        upper = fk < n                                    # face on the upper side
        kk = k % m
        xi = ring[kk][0]
        return surface_uv(eta[i], xi, upper, u0, u1)

    md = loft(rings, uv_fn=uv_fn, cap_start=cap_start, cap_end=cap_end)
    if md.signed_volume() < 0:
        md.flip()
    if mirror:
        md.mirror_x()
    return md


def build_wings(mat):
    spine = P.wing_spine()
    obs = []
    for side, mirror in (("R", False), ("L", True)):
        md = build_surface(spine, "wing_" + side, [mat], mirror=mirror)
        obs.append(to_object(md, "wing_" + side, [mat], sharp_angle=40))
    return obs


def build_tail(mat):
    obs = []
    hs = P.hstab_spine()
    for side, mirror in (("R", False), ("L", True)):
        md = build_surface(hs, "hstab_" + side, [mat], n=22, u0=0.005, u1=0.495, mirror=mirror)
        obs.append(to_object(md, "hstab_" + side, [mat], sharp_angle=40))
    md = build_surface(P.fin_spine(), "fin", [mat], n=24, u0=0.505, u1=0.995)
    obs.append(to_object(md, "fin", [mat], sharp_angle=40))
    return obs


# ------------------------------------------------------------------ engines
NAC_PARTS = ["hubdisk", "liner", "lip", "cowl", "bypass", "core", "nozzle", "plug"]


def build_engine(side, mat_nac, mat_fan):
    sx = 1 if side == "R" else -1
    O = (sx * P.ENG_X, P.y_of(P.ENG_S0), P.ENG_Z)
    A, B1, B2 = (0, -1, 0), (1, 0, 0), (0, 0, 1)
    prof = P.nacelle_profile()
    md = lathe([(a, r) for a, r, _ in prof], O, A, B1, B2, nseg=64, u0=0.005, u1=0.795)
    nac = to_object(md, "nacelle_" + side, [mat_nac], sharp_angle=55)
    # spinner
    sp = [(0.50, 0.0), (0.53, 0.05), (0.60, 0.12), (0.72, 0.20), (0.86, 0.265), (1.00, 0.305),
          (1.15, 0.33), (1.31, 0.34)]
    md = lathe(sp, O, A, B1, B2, nseg=48, u0=0.81, u1=0.995)
    spin = to_object(md, "spinner_" + side, [mat_nac], sharp_angle=70)
    # fan: 36 blades, each a thin twisted section lofted root -> tip
    fan = MeshData()
    nb = 36
    radii = np.linspace(0.31, 0.858, 7)
    for b in range(nb):
        phi0 = 2 * math.pi * b / nb
        rings = []
        for r in radii:
            f = (r - radii[0]) / (radii[-1] - radii[0])
            beta = math.radians(38 + 26 * f)          # stagger from the axis
            c = 0.20 + 0.07 * f
            th = 0.022 * (1 - f) + 0.006
            sec = [(-0.5, 0.0), (0.0, th / 2), (0.5, 0.0), (0.0, -th / 2)]
            ring = []
            for (xc, yt) in sec:
                axial = 0.98 + xc * c * math.cos(beta) - yt * math.sin(beta)
                tang = xc * c * math.sin(beta) + yt * math.cos(beta)
                ang = phi0 + tang / r
                ring.append(np.array(O) + axial * np.array(A) +
                            r * (math.cos(ang) * np.array(B1) + math.sin(ang) * np.array(B2)))
            rings.append(ring)
        bl = loft(rings, cap_start=True, cap_end=True)
        if bl.signed_volume() < 0:
            bl.flip()
        fan.merge(bl)
    fan_ob = to_object(fan, "fan_" + side, [mat_fan], sharp_angle=30)
    return [nac, spin, fan_ob]


def build_pylon(side, mat):
    sx = 1 if side == "R" else -1
    ss = np.linspace(11.55, 18.3, 30)
    rings = []
    n = 16
    for s in ss:
        a = s - P.ENG_S0
        # half width
        hw = 0.19 * min(1.0, (s - 11.5) / 0.7) ** 0.5 * min(1.0, (18.35 - s) / 1.6) ** 0.6
        hw = max(hw, 0.02)
        if a <= 2.90:
            zb = P.ENG_Z + P.nacelle_r_outer(a) - 0.05
        else:
            zc = P.ENG_Z + P.nacelle_r_core(min(a, 3.95)) - 0.04
            # rise towards the wing behind the core nozzle
            k = np.clip((s - 15.0) / 3.3, 0, 1)
            zb = zc + (P.wing_plane_z(P.ENG_X) - 0.30 - zc) * k ** 1.6
        x = P.ENG_X
        le = P.wing_le_s(x)
        plane = P.wing_plane_z(x) + 0.05
        if s < le:
            zt = P.ENG_Z + P.nacelle_r_outer(min(a, 2.9)) + 0.18 + (plane - (P.ENG_Z + 1.28)) * \
                np.clip((s - 11.6) / (le - 11.6), 0, 1) ** 1.3
            zt = max(zt, zb + 0.15)
        else:
            zt = plane
        zt = max(zt, zb + 0.08)
        ring = []
        for k in range(n):
            ang = 2 * math.pi * k / n
            cx, cz = math.sin(ang), math.cos(ang)
            ex = 2 / 3.0
            px = hw * math.copysign(abs(cx) ** ex, cx)
            pz = math.copysign(abs(cz) ** ex, cz)
            z = (zt + zb) / 2 + pz * (zt - zb) / 2
            ring.append((sx * x + px, P.y_of(s), z))
        rings.append(ring)
    md = loft(rings, cap_start=True, cap_end=True)
    if md.signed_volume() < 0:
        md.flip()
    return to_object(md, "pylon_" + side, [mat], sharp_angle=60)


# ------------------------------------------------------------------ fairings
def build_belly(mat):
    ss = np.linspace(9.8, 24.8, 46)
    n = 40
    rings = []
    for s in ss:
        f = (s - ss[0]) / (ss[-1] - ss[0])
        ramp = math.sin(math.pi * min(1.0, f / 0.28) / 2) ** 2 * \
            math.sin(math.pi * min(1.0, (1 - f) / 0.38) / 2) ** 2
        hw = 0.6 + (2.30 - 0.6) * ramp
        zbot = P.Z_BOT + 0.03 - 0.22 * ramp
        ztop = 3.35
        zmid = 2.9
        ring = []
        for k in range(n):
            ang = 2 * math.pi * k / n          # 0 = top, pi = bottom
            c, sn = math.cos(ang), math.sin(ang)
            ex = 2 / 2.8
            px = hw * math.copysign(abs(sn) ** ex, sn)
            if c >= 0:
                z = zmid + (ztop - zmid) * c
            else:
                z = zmid - (zmid - zbot) * abs(c) ** ex
            ring.append((px, P.y_of(s), z))
        rings.append(ring)
    md = loft(rings, cap_start=True, cap_end=True)
    if md.signed_volume() < 0:
        md.flip()
    return to_object(md, "belly_fairing", [mat], sharp_angle=60)


def wing_lower_z(x, s):
    """Approximate lower-surface height of the right wing at (x, s) (for attaching parts)."""
    spine = P.wing_spine()[:25]
    xs = [st["x"] for st in spine]
    i = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2))
    f = (x - xs[i]) / (xs[i + 1] - xs[i])
    st = {k: spine[i][k] + (spine[i + 1][k] - spine[i][k]) * f for k in
          ("x", "z", "tx", "tz", "s_le", "chord", "tc", "twist", "camber")}
    xi = float(np.clip((s - st["s_le"]) / st["chord"], 0, 1))
    return float(section_point(st, xi, -1)[2]), st


def build_flap_fairings(mat):
    md_all = MeshData()
    for x in (6.6, 9.6, 12.5):
        z_te, st = wing_lower_z(x, 0)
        s_le, c = st["s_le"], st["chord"]
        s0, s1 = s_le + 0.45 * c, s_le + c + 1.25 + 0.15 * c
        ss = np.linspace(s0, s1, 22)
        rings = []
        n = 14
        for s in ss:
            f = (s - s0) / (s1 - s0)
            zl, _ = wing_lower_z(x, min(s, s_le + c * 0.999))
            plane = st["z"] + 0.02
            depth = 0.42 * math.sin(math.pi * min(1.0, f / 0.45) / 2) * (1 - f) ** 0.5 + 0.02
            hw = 0.17 * math.sin(math.pi * min(1.0, f / 0.3) / 2) * (1 - f) ** 0.35 + 0.01
            top = plane if s < s_le + c else plane - (s - s_le - c) * 0.05
            bot = min(zl, top - 0.05) - depth
            ring = []
            for k in range(n):
                ang = 2 * math.pi * k / n
                cx, cz = math.sin(ang), math.cos(ang)
                z = (top + bot) / 2 + cz * (top - bot) / 2
                ring.append((x + hw * cx, P.y_of(s), z))
            rings.append(ring)
        md = loft(rings, cap_start=True, cap_end=True)
        if md.signed_volume() < 0:
            md.flip()
        md_all.merge(md)
    right = to_object(md_all, "flap_fairings_R", [mat], sharp_angle=60)
    md_all.mirror_x()
    left = to_object(md_all, "flap_fairings_L", [mat], sharp_angle=60)
    return [right, left]


# ------------------------------------------------------------------ landing gear
def wheel_md(scale_a=1.0, scale_r=1.0, mat_tire=0, mat_rim=1, O=(0, 0, 0), outboard=1):
    """Twin-wall tire + rim, axis along X, centred at O. outboard=+1 puts the hub dish
    on +X."""
    tire = [(-0.170, 0.272), (-0.195, 0.300), (-0.206, 0.360), (-0.205, 0.430), (-0.192, 0.500),
            (-0.160, 0.548), (-0.110, 0.566), (-0.040, 0.5715), (0.040, 0.5715), (0.110, 0.566),
            (0.160, 0.548), (0.192, 0.500), (0.205, 0.430), (0.206, 0.360), (0.195, 0.300),
            (0.170, 0.272)]
    rim_out = [(0.168, 0.262), (0.150, 0.250), (0.115, 0.225), (0.100, 0.150), (0.108, 0.090),
               (0.130, 0.070), (0.135, 0.0)]
    rim_in = [(-0.135, 0.0), (-0.12, 0.10), (-0.15, 0.20), (-0.168, 0.262)]
    prof = rim_in + tire + rim_out
    mats = [mat_rim] * (len(rim_in) - 1) + [mat_rim] + [mat_tire] * (len(tire) - 1) + \
        [mat_rim] * (len(rim_out) + 1)
    prof = [(a * scale_a * outboard, r * scale_r) for a, r in prof]
    md = lathe(prof, O, (1, 0, 0), (0, 1, 0), (0, 0, 1), nseg=48,
               mat_fn=lambda fi, fk: mats[min(fi, len(mats) - 1)])
    return md


def gear_main(side, mats):
    """mats: [gear_grey, chrome, door_white, dark]"""
    sx = 1 if side == "R" else -1
    x = sx * P.HALF_TRACK
    z_top = 2.95
    md = MeshData()
    md.merge(cylinder((x, 0, z_top), (x, 0, 1.22), 0.125, 20, mat=0))
    md.merge(cylinder((x, 0, 1.30), (x, 0, 0.62), 0.088, 20, mat=1))
    md.merge(cylinder((x - 0.40, 0, 0.56), (x + 0.40, 0, 0.56), 0.07, 16, mat=0))
    md.merge(cylinder((x, 0, 0.62), (x, 0, 0.50), 0.13, 16, mat=0))       # axle housing
    # side stay to the wing root / belly
    md.merge(cylinder((x, 0.05, 1.85), (sx * 1.95, -0.25, 2.70), 0.055, 12, mat=0))
    md.merge(cylinder((x, -0.05, 1.70), (sx * 1.95, -0.15, 2.55), 0.04, 10, mat=0))
    # torque links (front)
    md.merge(box((x, 0.13, 1.08), (0.05, 0.10, 0.30), mat=0))
    md.merge(box((x, 0.13, 0.80), (0.05, 0.10, 0.30), mat=0))
    # brake lines
    md.merge(cylinder((x + sx * 0.12, -0.05, 2.6), (x + sx * 0.10, -0.05, 0.70), 0.012, 6, mat=3))
    # leg door: curved panel on the outboard side of the strut
    rings = []
    for z in np.linspace(1.35, 2.62, 6):
        ring = []
        for yy in np.linspace(-0.50, 0.55, 7):
            bulge = 0.06 * (1 - (yy / 0.55) ** 2)
            ring.append((x + sx * (0.20 + bulge), yy, z))
        rings.append(ring)
    door = MeshData()
    # double-sided thin panel
    for off, mat in ((0.0, 2), (-0.025, 3)):
        r2 = [[(p[0] - sx * off, p[1], p[2]) for p in ring] for ring in rings]
        d = loft(r2, closed=False, mat_fn=lambda fi, fk, m=mat: m)
        door.merge(d)
    # orient outward side
    md.merge(door)
    ob = to_object(md, "gear_main_" + side, mats, sharp_angle=40)
    return ob


def gear_nose(mats):
    s = P.S_NOSE_GEAR
    y = P.y_of(s)
    md = MeshData()
    md.merge(cylinder((0, y, 2.15), (0, y, 1.05), 0.095, 18, mat=0))
    md.merge(cylinder((0, y, 1.12), (0, y + 0.06, 0.45), 0.068, 18, mat=1))
    md.merge(cylinder((-0.20, y + 0.06, 0.381), (0.20, y + 0.06, 0.381), 0.05, 12, mat=0))
    md.merge(cylinder((0, y + 0.06, 0.48), (0, y + 0.06, 0.34), 0.08, 12, mat=0))
    # drag brace forward-up into the bay
    md.merge(cylinder((0, y, 1.55), (0, y + 1.05, 2.05), 0.045, 10, mat=0))
    # steering collar and torque links
    md.merge(cylinder((0, y, 1.30), (0, y, 1.12), 0.12, 16, mat=0))
    md.merge(box((0, y + 0.12, 0.95), (0.04, 0.09, 0.26), mat=0))
    md.merge(box((0, y + 0.12, 0.70), (0.04, 0.09, 0.26), mat=0))
    # taxi / take-off lights on the strut (lens material = 4)
    md.merge(box((0, y + 0.12, 1.42), (0.30, 0.06, 0.08), mat=0))
    for lx in (-0.10, 0.10):
        md.merge(cylinder((lx, y + 0.13, 1.42), (lx, y + 0.20, 1.42), 0.045, 12, mat=4))
    # aft gear doors attached to the leg, both sides
    for sx in (-1, 1):
        rings = []
        for z in np.linspace(1.35, 1.95, 4):
            rings.append([(sx * 0.40, y + yy, z) for yy in np.linspace(-0.55, 0.25, 4)])
        for off, mat in ((0.0, 2), (-0.02, 3)):
            r2 = [[(p[0] - sx * off, p[1], p[2]) for p in ring] for ring in rings]
            md.merge(loft(r2, closed=False, mat_fn=lambda fi, fk, m=mat: m))
    return to_object(md, "gear_nose", mats, sharp_angle=40)


# ------------------------------------------------------------------ small parts
def build_details(mats):
    """mats: dict name -> material. Antennas, probes, APU pipe, lights, static wicks."""
    obs = []
    # APU exhaust pipe at the tail-cone tip
    zc = 0.5 * (P.Z_TAIL_TOP + P.Z_TAIL_BOT)
    prof = [(0.0, 0.0), (0.0, 0.20), (0.05, 0.215), (0.40, 0.235), (0.42, 0.27), (0.38, 0.29),
            (-0.40, 0.30)]
    md = lathe(prof[::-1], (0, P.y_of(P.L) + 0.4, zc), (0, -1, 0), (1, 0, 0), (0, 0, 1),
               nseg=32)
    md.flip()
    obs.append(to_object(md, "apu_exhaust", [mats["dark_metal"]], sharp_angle=50))

    # blade antennas
    ant = MeshData()

    def blade(s, phi, h, c, t=0.03):
        x0, z0 = P.fus_point(np.array([s]), np.array([phi]))
        x0, z0 = float(x0[0]), float(z0[0])
        nrm = np.array([math.sin(phi), 0, math.cos(phi)])
        rings = []
        for f in np.linspace(-0.05, 1.0, 5):
            cc = c * (1 - 0.45 * max(f, 0))
            sh = 0.6 * h * max(f, 0)
            ring = []
            for (xc, yt) in [(0, 0), (0.5, 1), (1, 0), (0.5, -1)]:
                side = np.array([math.cos(phi), 0, -math.sin(phi)])
                p = np.array([x0, P.y_of(s), z0]) + nrm * (f * h) + side * yt * t / 2
                p[1] -= xc * cc + sh
                ring.append(p)
            rings.append(ring)
        b = loft(rings, cap_start=True, cap_end=True)
        if b.signed_volume() < 0:
            b.flip()
        ant.merge(b)
    blade(9.6, 0.0, 0.32, 0.38)
    blade(20.5, 0.0, 0.30, 0.38)
    blade(13.5, 0.0, 0.10, 0.30, 0.10)       # satcom-style low fairing
    blade(6.4, math.pi, 0.30, 0.36)
    blade(26.5, math.pi, 0.22, 0.30)
    obs.append(to_object(ant, "antennas", [mats["antenna"]], sharp_angle=50))

    # pitot probes, both sides
    pit = MeshData()
    for sx in (-1, 1):
        for s, dz in ((2.55, 0.0), (2.85, -0.25)):
            phi = sx * math.radians(112)
            x0, z0 = P.fus_point(np.array([s]), np.array([phi]))
            x0, z0 = float(x0[0]), float(z0[0]) + dz
            base = np.array([x0 - sx * 0.02, P.y_of(s), z0])
            tip = base + np.array([sx * 0.13, 0, -0.02])
            pit.merge(cylinder(base, tip, 0.018, 8))
            pit.merge(cylinder(tip, tip + np.array([0, 0.16, 0]), 0.009, 8))
    obs.append(to_object(pit, "probes", [mats["chrome"]], sharp_angle=50))

    # lights: beacon top/bottom (red), wingtip nav (port red, starboard green)
    red, green = MeshData(), MeshData()
    for s, phi in ((17.0, 0.0), (15.2, math.pi)):
        x0, z0 = P.fus_point(np.array([s]), np.array([phi]))
        n = 1 if phi == 0 else -1
        p = np.array([0, P.y_of(s), float(z0[0])])
        red.merge(cylinder(p - np.array([0, 0, n * 0.02]), p + np.array([0, 0, n * 0.09]), 0.06, 12))
    if True:
        # belly fairing bottom beacon sits lower
        pass
    spine = P.wing_spine()
    tip = spine[24]
    for sx, md_l in ((-1, red), (1, green)):
        p = np.array([sx * (tip["x"] + 0.05), P.y_of(tip["s_le"] + 0.12), tip["z"]])
        md_l.merge(cylinder(p - np.array([sx * 0.05, 0, 0]), p + np.array([sx * 0.06, 0, 0]),
                            0.05, 12))
    obs.append(to_object(red, "light_red", [mats["light_red"]], sharp_angle=50))
    obs.append(to_object(green, "light_green", [mats["light_green"]], sharp_angle=50))

    # static wicks on the aileron, sharklet, elevators and rudder trailing edges
    wk = MeshData()
    for st in (spine[19], spine[21], spine[23]):
        for sx in (-1, 1):
            te = section_point(st, 1.0, 0)
            p0 = np.array([sx * te[0], te[1], te[2]])
            wk.merge(cylinder(p0 + np.array([0, 0.05, 0]), p0 + np.array([0, -0.22, -0.01]), 0.008, 6))
    for st in P.hstab_spine()[-4::2]:
        for sx in (-1, 1):
            te = section_point(st, 1.0, 0)
            p0 = np.array([sx * te[0], te[1], te[2]])
            wk.merge(cylinder(p0 + np.array([0, 0.04, 0]), p0 + np.array([0, -0.18, 0]), 0.007, 6))
    for st in P.fin_spine()[-6::2]:
        te = section_point(st, 1.0, 0)
        wk.merge(cylinder(te + np.array([0, 0.04, 0]), te + np.array([0, -0.20, 0]), 0.007, 6))
    obs.append(to_object(wk, "static_wicks", [mats["dark_metal"]], sharp_angle=50))

    # main wheel wells in the belly fairing (dark recesses seen from low angles)
    ww = MeshData()
    for sx in (-1, 1):
        cx, cyy = sx * 1.25, 0.0
        rings = []
        zb = P.Z_BOT - 0.17
        for rr in (0.64, 0.6, 0.0):
            ring = []
            for k in range(32):
                a = 2 * math.pi * k / 32
                ring.append((cx + rr * math.cos(a), cyy + rr * 1.05 * math.sin(a),
                             zb + (0.0 if rr > 0.62 else 0.0)))
            rings.append(ring)
        md = loft(rings[:2], cap_end=True)
        ww.merge(md)
    obs.append(to_object(ww, "wheel_wells", [mats["well"]], sharp_angle=80))
    return obs


# ------------------------------------------------------------------ assembly
def ensure_collection():
    coll = bpy.data.collections.get(COLL)
    if coll is None:
        coll = bpy.data.collections.new(COLL)
        bpy.context.scene.collection.children.link(coll)
    for o in list(coll.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    return coll


def build_all(mats):
    """mats: dict of materials by role. Returns dict of objects by name."""
    ensure_collection()
    obs = {}

    def reg(o):
        obs[o.name] = o
        return o
    reg(build_fuselage(mats["fuselage"]))
    for o in build_wings(mats["wing"]):
        reg(o)
    for o in build_tail(mats["tail"]):
        reg(o)
    for side in ("R", "L"):
        for o in build_engine(side, mats["nacelle"], mats["fan"]):
            reg(o)
        reg(build_pylon(side, mats["paint_white"]))
    reg(build_belly(mats["paint_belly"]))
    for o in build_flap_fairings(mats["paint_belly"]):
        reg(o)
    gm = [mats["gear"], mats["chrome"], mats["paint_white"], mats["dark_metal"], mats["lens"]]
    for side in ("R", "L"):
        g = reg(gear_main(side, gm))
        # pivot at the top of the strut, wheels as children with their own origin
        piv = Vector((g.data.vertices[0].co.x, 0.0, 2.95))
        g.data.transform(__import__("mathutils").Matrix.Translation(-piv))
        g.location = piv
        sx = 1 if side == "R" else -1
        for j, dx in enumerate((-0.465, 0.465)):
            outb = 1 if dx * sx > 0 else -1
            md = wheel_md(O=(0, 0, 0), outboard=outb * sx)
            w = to_object(md, f"wheel_main_{side}_{'out' if outb > 0 else 'in'}",
                          [mats["tire"], mats["rim"]], sharp_angle=60)
            w.parent = g
            w.location = Vector((sx * P.HALF_TRACK + dx, 0, 0.56)) - piv
            reg(w)
    gn = reg(gear_nose(gm))
    piv = Vector((0, P.y_of(P.S_NOSE_GEAR), 2.15))
    gn.data.transform(__import__("mathutils").Matrix.Translation(-piv))
    gn.location = piv
    for side, dx in (("L", -0.27), ("R", 0.27)):
        md = wheel_md(scale_a=0.55, scale_r=0.6667, O=(0, 0, 0), outboard=1 if dx > 0 else -1)
        w = to_object(md, f"wheel_nose_{side}", [mats["tire"], mats["rim"]], sharp_angle=60)
        w.parent = gn
        w.location = Vector((dx, P.y_of(P.S_NOSE_GEAR) + 0.06, 0.381)) - piv
        reg(w)
    for o in build_details(mats):
        reg(o)
    bpy.context.view_layer.update()
    return obs


def placeholder_materials():
    return {
        "fuselage": placeholder("M_Fuselage", (0.85, 0.85, 0.85)),
        "wing": placeholder("M_Wing", (0.55, 0.57, 0.6)),
        "tail": placeholder("M_Tail", (0.03, 0.10, 0.13)),
        "nacelle": placeholder("M_Nacelle", (0.85, 0.85, 0.85)),
        "fan": placeholder("M_Fan", (0.5, 0.5, 0.52), 1.0, 0.35),
        "paint_white": placeholder("M_PaintWhite", (0.85, 0.85, 0.85)),
        "paint_belly": placeholder("M_PaintBelly", (0.6, 0.62, 0.64)),
        "gear": placeholder("M_Gear", (0.6, 0.6, 0.6), 0.3, 0.45),
        "chrome": placeholder("M_Chrome", (0.9, 0.9, 0.9), 1.0, 0.1),
        "dark_metal": placeholder("M_DarkMetal", (0.08, 0.08, 0.08), 0.8, 0.5),
        "lens": placeholder("M_Lens", (0.9, 0.9, 0.85)),
        "tire": placeholder("M_Tire", (0.03, 0.03, 0.03), 0.0, 0.85),
        "rim": placeholder("M_Rim", (0.55, 0.56, 0.58), 0.9, 0.35),
        "antenna": placeholder("M_Antenna", (0.2, 0.2, 0.2)),
        "light_red": placeholder("M_LightRed", (0.8, 0.05, 0.03)),
        "light_green": placeholder("M_LightGreen", (0.05, 0.8, 0.1)),
        "well": placeholder("M_Well", (0.05, 0.05, 0.05), 0.0, 0.8),
    }
