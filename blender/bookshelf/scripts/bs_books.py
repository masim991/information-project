"""Book mesh generator. Book-local frame: origin bottom-back-centre, X = thickness
(+X = front cover side), -Y = spine (faces the viewer when shelved), Z = height."""
import math
import bmesh
import bpy
from mathutils import Vector
from bs_common import MeshBuilder


def _rect_map(rect, ul, vl):
    u0, v0, w, h = rect
    return (u0 + w * (0.015 + 0.97 * ul), v0 + h * (0.015 + 0.97 * vl))


def book_geometry(T, D, H, layout, rng, hero=False, n_arc=9, bands=(), b=0.0025,
                  page_off=0.0):
    """Return dict of MeshBuilders: 'body' (+ 'cover', 'leaves' for heroes).
    layout: rects (u0, v0, w, h) for 'cover', 'inner', 'paper', 'pages', 'hband' and
    spine ul range 'spine' (a, b)."""
    sq = 0.003                      # square: board overhang past the page block
    bulge = min(max(0.22 * T, 0.004), 0.009)
    sa, sb = layout["spine"]
    cov, inner = layout["cover"], layout["inner"]
    H_eff = H

    # ---- cover shell profile ------------------------------------------------------
    outer, inn = [], []             # (x, y, ul, theta or None)
    for i in range(n_arc):
        th = math.pi * i / (n_arc - 1)
        ul = sa + (sb - sa) * i / (n_arc - 1)
        outer.append((T / 2 * math.cos(th), -D + bulge - bulge * math.sin(th), ul, th))
        inn.append(((T / 2 - b) * math.cos(th), -D + bulge - (bulge - b) * math.sin(th), ul, None))
    if not hero:
        outer = [(T / 2, 0.0, 0.0, None)] + outer
        inn = [(T / 2 - b, 0.0, 0.0, None)] + inn
    outer = outer + [(-T / 2, 0.0, 1.0, None)]
    inn = inn + [(-T / 2 + b, 0.0, 1.0, None)]
    loop = outer + inn[::-1]
    n_o = len(outer)

    # z rings (raised bands on heroes)
    zs = [(0.0, 0.0), (H, 0.0)]
    for zc in bands:
        for dz, o in ((-0.007, 0.0), (-0.004, 0.6), (-0.0015, 1.0), (0.0015, 1.0),
                      (0.004, 0.6), (0.007, 0.0)):
            zs.append((zc * H + dz, o * 0.0013))
    zs.sort()

    mb = MeshBuilder()
    rings = []
    for z, off in zs:
        ring = []
        for k, (x, y, ul, th) in enumerate(loop):
            if th is not None and off > 0 and 0 < th < math.pi:
                dx, dy = math.cos(th) * 0.5, -math.sin(th)
                l = math.hypot(dx, dy)
                s = off * math.sin(th) ** 0.5
                x, y = x + dx / l * s, y + dy / l * s
            ring.append(mb.v((x, y, z)))
        rings.append(ring)
    L = len(loop)
    for r in range(len(rings) - 1):
        z0, z1 = zs[r][0] / H, zs[r + 1][0] / H
        for k in range(L):
            k2 = (k + 1) % L
            is_inner = k >= n_o
            ul0, ul1 = loop[k][2], loop[k2][2]
            if k == n_o - 1 or k == L - 1:          # board end faces (fore edge)
                ul1 = ul0 + (0.01 if ul0 < 0.5 else -0.01)
            rect = inner if is_inner else cov
            uvs = [_rect_map(rect, ul0, z0), _rect_map(rect, ul1, z0),
                   _rect_map(rect, ul1, z1), _rect_map(rect, ul0, z1)]
            mb.f([rings[r][k], rings[r][k2], rings[r + 1][k2], rings[r + 1][k]], uvs, part=0)
    # caps: strips between outer[i] and its inner partner
    for ring, vl_o, vl_i in ((rings[0], 0.004, 0.012), (rings[-1], 0.996, 0.988)):
        for i in range(n_o - 1):
            a, bb = ring[i], ring[i + 1]
            c, d = ring[L - 2 - i], ring[L - 1 - i]
            ul0, ul1 = loop[i][2], loop[i + 1][2]
            uvs = [_rect_map(cov, ul0, vl_o), _rect_map(cov, ul1, vl_o),
                   _rect_map(cov, ul1, vl_i), _rect_map(cov, ul0, vl_i)]
            mb.f([a, bb, c, d], uvs, part=0)

    # ---- page block ------------------------------------------------------------------
    Tp = T - 2 * b - 0.0007
    m = 7
    c_fore = bulge * 0.7
    xs = [-Tp / 2 + Tp * i / (m - 1) for i in range(m)]

    def y_front(x):
        r = T / 2 - b
        th = math.acos(max(-1.0, min(1.0, x / r)))
        return -D + bulge - (bulge - b) * math.sin(th) + 0.0009

    pz = [sq, H * 0.5 + rng.uniform(-0.01, 0.01), H - sq]
    prings = []
    for j, z in enumerate(pz):
        fr, bk = [], []
        for i, x in enumerate(xs):
            t = 2 * x / Tp
            jit = 0.0 if j == 0 else rng.uniform(-0.0004, 0.0004)
            zz = z + (rng.uniform(-0.0003, 0.0002) if j == 2 else 0.0)
            fr.append(mb.v((x, y_front(x), zz)))
            bk.append(mb.v((x, -sq - c_fore * (1 - t * t) + jit, zz)))
        prings.append(fr + bk[::-1])
    P = 2 * m
    pg = layout["pages"]
    paper = layout["paper"]

    def pages_uv(along, x):
        return (pg[0] + pg[2] * (page_off + along / 0.36 * 0.42),
                pg[1] + pg[3] * (0.03 + 0.94 * min(1.0, (x + Tp / 2) / 0.075)))

    for r in range(len(prings) - 1):
        for k in range(P):
            k2 = (k + 1) % P
            ia, ib = prings[r][k], prings[r][k2]
            ic, idd = prings[r + 1][k2], prings[r + 1][k]
            if k == m - 1 or k == P - 1:              # big side faces of the block (paper)
                vs = [mb.verts[i] for i in (ia, ib, ic, idd)]
                uvs = [_rect_map(paper, min(1, max(0, -v.y / D)), v.z / H) for v in vs]
                if k == P - 1:
                    uvs = [(paper[0] + paper[2] - (u - paper[0]), vv) for u, vv in uvs]
            else:
                vs = [mb.verts[i] for i in (ia, ib, ic, idd)]
                uvs = [pages_uv(v.z, v.x) for v in vs]
            mb.f([ia, ib, ic, idd], uvs, part=1)
    for ring, top in ((prings[0], False), (prings[-1], True)):
        for i in range(m - 1):
            a, bb = ring[i], ring[i + 1]
            c, d = ring[P - 2 - i], ring[P - 1 - i]
            vs = [mb.verts[q] for q in (a, bb, c, d)]
            uvs = [pages_uv(-v.y, v.x) for v in vs]
            mb.f([a, bb, c, d], uvs, part=1)

    # ---- headbands ------------------------------------------------------------------------
    hb = layout["hband"]
    r_hb = 0.0018
    nseg = 6
    for zc in (sq, H - sq):
        yc = y_front(0.0) + r_hb * 0.6
        ends = []
        for x in (-Tp / 2 + 0.0005, Tp / 2 - 0.0005):
            ring = []
            for s in range(nseg):
                a = 2 * math.pi * s / nseg
                ring.append(mb.v((x, yc + r_hb * math.cos(a), zc + r_hb * math.sin(a))))
            ends.append(ring)
        for s in range(nseg):
            s2 = (s + 1) % nseg
            uu0 = page_off * 0.5
            uu1 = uu0 + Tp / 0.09
            uvs = [(hb[0] + hb[2] * uu0, hb[1] + hb[3] * s / nseg),
                   (hb[0] + hb[2] * uu0, hb[1] + hb[3] * (s + 1) / nseg),
                   (hb[0] + hb[2] * uu1, hb[1] + hb[3] * (s + 1) / nseg),
                   (hb[0] + hb[2] * uu1, hb[1] + hb[3] * s / nseg)]
            mb.f([ends[0][s], ends[0][s2], ends[1][s2], ends[1][s]], uvs, part=2)
        cuv = [(hb[0] + hb[2] * 0.5, hb[1] + hb[3] * 0.5)] * nseg
        mb.f(ends[0][::-1], cuv, part=2)
        mb.f(ends[1], cuv, part=2)

    out = {"body": mb, "bulge": bulge, "Tp": Tp, "sq": sq, "b": b, "y_front": y_front}

    if hero:
        # ---- separate front board (hinged) -------------------------------------------
        hinge = Vector((T / 2 - b / 2, -D + bulge, 0.0))
        cb = MeshBuilder()
        x0, x1 = T / 2 - b, T / 2
        y0, y1 = -D + bulge, 0.0
        sa_ = sa
        corners = {}
        for xi, x in enumerate((x0, x1)):
            for yi, y in enumerate((y0, y1)):
                for zi, z in enumerate((0.0, H)):
                    corners[(xi, yi, zi)] = cb.v(Vector((x, y, z)) - hinge)

        def ulb(y):  # fore edge (y=0) -> 0, hinge -> spine start
            return sa_ * (y - y1) / (y0 - y1)
        C = corners
        # outer +X face
        cb.f([C[1, 1, 0], C[1, 0, 0], C[1, 0, 1], C[1, 1, 1]],
             [_rect_map(cov, ulb(y1), 0), _rect_map(cov, ulb(y0), 0),
              _rect_map(cov, ulb(y0), 1), _rect_map(cov, ulb(y1), 1)])
        # inner -X face (endpaper)
        cb.f([C[0, 0, 0], C[0, 1, 0], C[0, 1, 1], C[0, 0, 1]],
             [_rect_map(inner, ulb(y0), 0), _rect_map(inner, ulb(y1), 0),
              _rect_map(inner, ulb(y1), 1), _rect_map(inner, ulb(y0), 1)])
        e = lambda a, b_: [_rect_map(cov, a, 0.004), _rect_map(cov, b_, 0.004),
                           _rect_map(cov, b_, 0.012), _rect_map(cov, a, 0.012)]
        cb.f([C[0, 1, 0], C[1, 1, 0], C[1, 1, 1], C[0, 1, 1]], e(0.0, 0.01))       # fore edge
        cb.f([C[1, 0, 0], C[0, 0, 0], C[0, 0, 1], C[1, 0, 1]], e(sa_ - 0.01, sa_))  # hinge side
        cb.f([C[0, 0, 0], C[1, 0, 0], C[1, 1, 0], C[0, 1, 0]], e(0.0, sa_))       # bottom
        cb.f([C[0, 1, 1], C[1, 1, 1], C[1, 0, 1], C[0, 0, 1]], e(0.0, sa_))       # top
        out["cover"] = cb
        out["hinge"] = hinge

        # ---- page leaves (pivot near the spine on the +X face of the block) -------------
        leaves = []
        lw = (-sq - c_fore) - (y_front(Tp / 2) + 0.002)
        lhinge = Vector((Tp / 2, y_front(Tp / 2) + 0.002, 0.0))
        for li in range(3):
            lb = MeshBuilder()
            nseg_l = 8
            xoff = 0.00006 * (3 - li)
            idx = []
            for s in range(nseg_l + 1):
                t = s / nseg_l
                bow = 0.0012 * math.sin(math.pi * t) * (1 + li * 0.3)
                for z in (sq + 0.001, H - sq - 0.001):
                    idx.append(lb.v((xoff + bow, t * lw, z)))
            for s in range(nseg_l):
                a, b0, c, d = idx[2 * s], idx[2 * s + 2], idx[2 * s + 3], idx[2 * s + 1]
                t0, t1 = s / nseg_l, (s + 1) / nseg_l
                zl0, zl1 = (sq + 0.001) / H, (H - sq - 0.001) / H
                lb.f([a, b0, c, d], [_rect_map(paper, 1 - t0, zl0), _rect_map(paper, 1 - t1, zl0),
                                     _rect_map(paper, 1 - t1, zl1), _rect_map(paper, 1 - t0, zl1)])
            leaves.append(lb)
        out["leaves"] = leaves
        out["leaf_hinge"] = lhinge
    return out


def finish_mesh(mb, name, bevel=0.0, sharp_angle=35.0):
    bm = mb.to_bmesh()
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    partl = bm.faces.layers.int.get("part")
    if bevel > 0:
        edges = []
        for e in bm.edges:
            if len(e.link_faces) == 2 and all(f[partl] == 0 for f in e.link_faces):
                if e.calc_face_angle(0.0) > math.radians(50):
                    edges.append(e)
        if edges:
            bmesh.ops.bevel(bm, geom=edges, offset=bevel, offset_type="OFFSET",
                            segments=2, profile=0.5, affect="EDGES", clamp_overlap=True,
                            loop_slide=True)
    for f in bm.faces:
        f.smooth = True
    lim = math.radians(sharp_angle)
    for e in bm.edges:
        if len(e.link_faces) != 2 or e.calc_face_angle(0.0) > lim:
            e.smooth = False
    me = bpy.data.meshes.get(name)
    if me:
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if "part" in me.attributes:
        me.attributes.remove(me.attributes["part"])
    return me
