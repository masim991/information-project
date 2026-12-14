"""Texture painter: draws livery, panel lines, windows, wear and dirt directly in UV space.

Every UV layout in ac_build.py is a surface parameterisation, so each texel maps back to
(station, angle) or (span, chord). Features are signed-distance shapes in metres,
antialiased by the texel size. Output per set: color (sRGB), nrm (OpenGL normal from a
height field), mr (R=1, G=roughness, B=metallic; glTF metallicRoughness layout).
Runs inside Blender (numpy only).
"""
import math
import os
import sys

import numpy as np

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import ac_params as P  # noqa: E402

TEAL = np.array([0x2d, 0x5c, 0x66]) / 255.0          # site colour, sRGB
WHITE = np.array([0.935, 0.940, 0.945])
BELLY = np.array([0.72, 0.735, 0.75])
WING_UP = np.array([0.66, 0.68, 0.70])
WING_LO = np.array([0.72, 0.735, 0.75])
WALK = np.array([0.30, 0.31, 0.33])
ALU = np.array([0.80, 0.81, 0.83])
GLASS = np.array([0.035, 0.045, 0.055])
FRAME = np.array([0.20, 0.21, 0.22])


# ------------------------------------------------------------------ helpers
def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def fill(d, aa):
    """coverage of an SDF (inside < 0), antialiased over aa metres"""
    return 1.0 - smooth(-aa, aa, d)


def groove(d, w):
    """panel-line profile around the SDF zero crossing (1 at the line)"""
    return np.exp(-(d / w) ** 2)


def rrect(px, py, cx, cy, hx, hy, r):
    qx = np.abs(px - cx) - hx + r
    qy = np.abs(py - cy) - hy + r
    out = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
    return out + np.minimum(np.maximum(qx, qy), 0) - r


def poly_sdf(px, py, pts):
    """signed distance to a convex/concave polygon (even-odd inside test)"""
    d = np.full(px.shape, 1e9)
    inside = np.zeros(px.shape, bool)
    n = len(pts)
    for i in range(n):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % n]
        ex, ey = bx - ax, by - ay
        wx, wy = px - ax, py - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, np.hypot(wx - ex * t, wy - ey * t))
        cond = ((ay > py) != (by > py)) & (px < (bx - ax) * (py - ay) / (by - ay + 1e-12) + ax)
        inside ^= cond
    return np.where(inside, -d, d)


def value_noise(h, w, cells_y, cells_x, seed):
    rng = np.random.default_rng(seed)
    g = rng.random((cells_y + 2, cells_x + 2))
    y = np.linspace(0, cells_y, h)[:, None]
    x = np.linspace(0, cells_x, w)[None, :]
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = y - y0, x - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx
    b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


def fbm(h, w, cy, cx, seed, octaves=4):
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        out += amp * value_noise(h, w, cy * 2 ** o, cx * 2 ** o, seed + o)
        tot += amp
        amp *= 0.5
    return out / tot


def normal_from_height(hgt, kx, ky):
    gy, gx = np.gradient(hgt)
    nx, ny, nz = -gx * kx, -gy * ky, np.ones_like(hgt)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / ln * 0.5 + 0.5, ny / ln * 0.5 + 0.5, nz / ln * 0.5 + 0.5], axis=-1)


def mix(base, col, m):
    return base * (1 - m[..., None]) + np.asarray(col) * m[..., None]


class TexSet:
    def __init__(self, name, h, w):
        self.name, self.h, self.w = name, h, w
        self.col = np.zeros((h, w, 3))
        self.rough = np.full((h, w), 0.3)
        self.metal = np.zeros((h, w))
        self.height = np.zeros((h, w))

    def maps(self, kx, ky):
        nrm = normal_from_height(self.height, kx, ky)
        mr = np.stack([np.ones_like(self.rough), self.rough, self.metal], axis=-1)
        return np.clip(self.col, 0, 1), nrm, np.clip(mr, 0, 1)


# ------------------------------------------------------------------ fuselage
WIN_Z = P.Z_C + 0.42
FLOOR_Z = P.Z_C - 0.55
DOORS = [(5.40, 0.81), (29.40, 0.81)]           # (centre station, width): door 1 and 4
EXITS = [14.55, 15.55]                           # overwing emergency exits


def window_stations():
    out = []
    s = 6.45
    while s < 28.6:
        ok = all(abs(s - e) > 0.48 for e in EXITS) and all(abs(s - c) > w / 2 + 0.25 for c, w in DOORS)
        if ok:
            out.append(s)
        s += 0.533
    return out


def fuselage(res=2048):
    h = w = res
    T = TexSet("fuselage", h, w)
    v = (np.arange(h) + 0.5) / h
    u = (np.arange(w) + 0.5) / w
    U, V = np.meshgrid(u, v)
    half = P.L / 2
    top = V >= 0.5
    s = np.where(top, (U - 0.005) / 0.99 * half, half + (U - 0.005) / 0.99 * half)
    vv = np.where(top, (V - 0.51) / 0.48, (V - 0.01) / 0.48)
    phi = np.clip(math.pi * (1 - vv), 0, math.pi)
    s = np.clip(s, 0, P.L)
    x, z = P.fus_point(s, phi)
    aa_s = half / (0.99 * w) * 0.9                  # texel size along s (m)
    aa = aa_s

    noise = fbm(h, w, 6, 24, 11)
    T.col[:] = WHITE * (0.985 + 0.03 * noise[..., None])
    T.rough[:] = 0.22 + 0.06 * noise

    # belly grey below the belly line (soft blend 2 cm)
    belly_line = 2.78
    m_belly = fill(z - belly_line, 0.012)
    T.col = mix(T.col, BELLY, m_belly)

    # cheatline: teal band under the windows, tapering forward, sweeping up at the tail
    t_tail = np.clip((s - 26.0) / 8.0, 0, None)
    rise = 2.05 * t_tail ** 2
    lo = 3.60 + rise
    hi = 3.92 + rise + 0.45 * t_tail ** 2
    taper = np.clip((s - 2.4) / 4.0, 0, 1) ** 0.8
    mid = 0.5 * (lo + hi)
    halfw = 0.5 * (hi - lo) * taper
    m_band = fill(np.abs(z - mid) - halfw, aa) * np.clip(taper * 6, 0, 1)
    pin_c = lo - 0.10
    m_pin = fill(np.abs(z - pin_c) - 0.022 * taper, aa) * (s > 3.6)
    side = phi > 0.25
    T.col = mix(T.col, TEAL, (m_band + m_pin).clip(0, 1) * side)

    # windscreen: 2 front panes (front projection) + 2 side panes per side (side projection)
    hgt = T.height
    pane_d = np.full((h, w), 1e9)
    front_zone = (s < 3.2) & (phi < math.radians(55))
    for (x0, x1) in ((0.07, 0.80),):
        poly = [(x0, 4.88), (x1, 4.98), (x1 - 0.06, 5.40), (x0, 5.47)]
        d = poly_sdf(x, z, poly)
        pane_d = np.where(front_zone, np.minimum(pane_d, d), pane_d)
    side_zone = (phi > math.radians(42)) & (phi < math.radians(105)) & (s > 1.5) & (s < 4.6)
    for poly in ([(2.12, 4.96), (3.02, 4.96), (3.02, 5.46), (2.40, 5.46)],
                 [(3.14, 4.97), (3.72, 4.98), (3.92, 5.22), (3.80, 5.42), (3.14, 5.46)]):
        d = poly_sdf(s, z, poly)
        pane_d = np.where(side_zone, np.minimum(pane_d, d), pane_d)
    m_frame = fill(pane_d - 0.045, aa)
    m_glass = fill(pane_d, aa)
    T.col = mix(T.col, FRAME, m_frame)
    T.col = mix(T.col, GLASS, m_glass)
    T.rough = np.where(m_glass > 0.5, 0.04, np.where(m_frame > 0.5, 0.45, T.rough))
    hgt -= 0.5 * m_frame + 0.3 * m_glass

    # cabin windows: rounded rects with a grey frame ring and recessed glass
    on_side = (phi > math.radians(35)) & (phi < math.radians(125))
    win_d = np.full((h, w), 1e9)
    for sk in window_stations():
        win_d = np.minimum(win_d, rrect(s, z, sk, WIN_Z, 0.115, 0.165, 0.085))
    # door and exit windows
    for c, _ in DOORS:
        win_d = np.minimum(win_d, rrect(s, z, c, WIN_Z + 0.12, 0.10, 0.13, 0.07))
    for c in EXITS:
        win_d = np.minimum(win_d, rrect(s, z, c, WIN_Z, 0.115, 0.165, 0.085))
    win_d = np.where(on_side, win_d, 1e9)
    m_wf = fill(win_d - 0.035, aa)
    m_wg = fill(win_d, aa)
    T.col = mix(T.col, np.array([0.55, 0.57, 0.6]), m_wf)
    T.col = mix(T.col, GLASS * 1.2, m_wg)
    T.rough = np.where(m_wg > 0.5, 0.05, T.rough)
    hgt -= 0.35 * m_wf + 0.6 * m_wg

    # panel lines: doors, exits, cargo-free belly, radome, nose gear doors, section joints
    lines = np.zeros((h, w))
    gw = max(aa * 0.9, 0.004)
    for c, wd in DOORS:
        d = rrect(s, z, c, FLOOR_Z + 0.93, wd / 2, 0.93, 0.16)
        lines = np.maximum(lines, groove(d, gw) * on_side)
        # handle recess
        d2 = rrect(s, z, c - 0.18, FLOOR_Z + 1.05, 0.06, 0.03, 0.02)
        lines = np.maximum(lines, fill(d2, aa) * 0.6 * on_side)
    for c in EXITS:
        d = rrect(s, z, c, WIN_Z - 0.1, 0.255, 0.505, 0.08)
        lines = np.maximum(lines, groove(d, gw) * on_side)
    for sj in (1.55, 6.10, 9.35, 13.10, 17.10, 21.30, 25.20, 28.60, 32.10, 35.20):
        lines = np.maximum(lines, 0.55 * groove(s - sj, gw))
    for zj in (P.Z_C + 1.35, P.Z_C - 0.95):
        lines = np.maximum(lines, 0.45 * groove(z - zj, gw) * (s > 5.5) * (s < 30))
    bottom = phi > math.radians(150)
    ngd = rrect(s, np.abs(x), 4.15, 0.0, 0.85, 0.37, 0.05)
    lines = np.maximum(lines, groove(ngd, gw) * bottom)
    lines = np.maximum(lines, 0.8 * groove(np.abs(x) - 0.004, gw) * bottom * (s > 3.3) * (s < 5.0))
    # rivet-row hint along the window belt
    for zr in (WIN_Z + 0.32, WIN_Z - 0.32):
        rv = groove(z - zr, gw * 0.7) * (0.5 + 0.5 * np.cos(2 * math.pi * s / 0.05))
        lines = np.maximum(lines, 0.18 * rv * on_side * (s > 6) * (s < 28.7))
    hgt -= lines
    T.col *= (1 - 0.10 * lines)[..., None]

    # dirt: behind the nose gear and around the APU, streaked along the flow
    streak = fbm(h, w, 40, 6, 23)
    m_ng = bottom * smooth(3.4, 5.4, s) * (1 - smooth(5.5, 9.5, s)) * smooth(0.35, 0.75, streak)
    m_apu = smooth(P.L - 1.3, P.L - 0.05, s) * (0.4 + 0.6 * smooth(0.3, 0.8, streak))
    grime = np.array([0.33, 0.31, 0.28])
    T.col = mix(T.col, grime, 0.18 * m_ng)
    T.col = mix(T.col, np.array([0.12, 0.115, 0.11]), 0.6 * m_apu)
    T.rough = T.rough + 0.25 * m_ng + 0.35 * m_apu
    return T


# ------------------------------------------------------------------ wings
def _spine_tables(spine):
    pts = np.array([[st["x"], st["z"]] for st in spine])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    eta = d / d[-1]
    tab = {k: np.array([st[k] for st in spine]) for k in ("x", "z", "s_le", "chord")}
    return eta, tab, d[-1]


def _surface_coords(h, w, u0, u1):
    v = (np.arange(h) + 0.5) / h
    u = (np.arange(w) + 0.5) / w
    U, V = np.meshgrid(u, v)
    upper = V >= 0.5
    xi = np.where(upper, (V - 0.505) / 0.49, (0.495 - V) / 0.49).clip(0, 1)
    eta = ((U - u0) / (u1 - u0)).clip(0, 1)
    return U, V, upper, xi, eta


def wing(res=2048):
    h = w = res
    T = TexSet("wing", h, w)
    spine = P.wing_spine()
    eta_t, tab, length = _spine_tables(spine)
    U, V, upper, xi, eta = _surface_coords(h, w, 0.005, 0.995)
    x = np.interp(eta, eta_t, tab["x"])
    zsp = np.interp(eta, eta_t, tab["z"])
    chord = np.interp(eta, eta_t, tab["chord"])
    s_le = np.interp(eta, eta_t, tab["s_le"])
    s = s_le + xi * chord
    sharklet = eta > eta_t[24] + 1e-4
    aa = 0.012
    gw = 0.009
    noise = fbm(h, w, 8, 16, 5)

    T.col = mix(np.zeros((h, w, 3)), WING_UP, upper.astype(float)) + \
        mix(np.zeros((h, w, 3)), WING_LO, (~upper).astype(float))
    T.col *= (0.97 + 0.05 * noise)[..., None]
    T.rough[:] = np.where(upper, 0.42, 0.38) + 0.08 * noise

    # walkway (upper, inboard of the engine) in dark grey, outlined
    wk = rrect(x, s - s_le, 3.6, 0.40 * chord + 0.0, 1.55, 0.95, 0.05)
    m_walk = fill(wk, aa) * upper * ~sharklet
    T.col = mix(T.col, WALK, m_walk)
    T.rough += 0.15 * m_walk
    # inboard dark wing-root area (anti-glare / walkway extension)
    m_root = fill(x - 2.0, aa) * upper
    T.col = mix(T.col, WALK * 1.15, m_root)

    # bare aluminium leading edge (slats nose) both surfaces
    le_w = np.where(sharklet, 0.0, 0.045)
    m_le = fill(xi - le_w, 0.004) * (x > 1.9)
    T.col = mix(T.col, ALU, m_le)
    T.metal = np.maximum(T.metal, m_le)
    T.rough = np.where(m_le > 0.5, 0.26 + 0.06 * noise, T.rough)

    # sharklet painted teal on both faces
    m_sh = smooth(eta_t[24] + 0.003, eta_t[24] + 0.03, eta) * 1.0
    T.col = mix(T.col, TEAL, m_sh)
    T.rough = np.where(m_sh > 0.5, 0.25, T.rough)

    # panel lines (planform positions)
    L_ = np.zeros((h, w))
    inb = ~sharklet
    # slats: chord line + spanwise splits
    L_ = np.maximum(L_, groove(xi - np.where(upper, 0.13, 0.10), 0.0025) * inb * (x > 2.3))
    for xs in (2.3, 4.75, 6.95, 9.7, 12.5, 15.3, 16.95):
        L_ = np.maximum(L_, groove(x - xs, gw) * (xi < 0.13) * inb)
    # flaps, ailerons, spoilers (upper) / flap & aileron lower lines
    fl = np.where(upper, 0.76, 0.80)
    span_te = (x > 1.98) & (x < 15.9)
    L_ = np.maximum(L_, groove(xi - fl, 0.0025) * span_te * inb)
    for xs in (1.98, 6.9, 13.0, 15.9):
        L_ = np.maximum(L_, groove(x - xs, gw) * (xi > fl - 0.002) * inb)
    sp = upper & (x > 4.3) & (x < 12.9)
    L_ = np.maximum(L_, groove(xi - 0.62, 0.0025) * sp)
    for xs in np.linspace(4.3, 12.9, 6):
        L_ = np.maximum(L_, groove(x - xs, gw) * sp * (xi > 0.62) * (xi < 0.76))
    # spar rivet rows and access panels (lower)
    for xr in (0.16, 0.64):
        L_ = np.maximum(L_, 0.25 * groove(xi - xr, 0.0018) * inb * (x > 2))
    for xc in np.arange(3.0, 16.0, 1.15):
        d = rrect(x, xi * chord, xc, 0.42 * np.interp(xc, tab["x"][:25], tab["chord"][:25]), 0.22, 0.12, 0.11)
        L_ = np.maximum(L_, 0.7 * groove(d, 0.008) * ~upper)
    T.height -= L_
    T.col *= (1 - 0.12 * L_)[..., None]

    # exhaust soot and gear grime on the lower surface, streaked chordwise
    streak = fbm(h, w, 5, 60, 41)
    m_ex = (~upper) * np.exp(-((x - P.ENG_X) / 0.85) ** 2) * smooth(0.15, 0.7, xi) * \
        smooth(0.35, 0.8, streak)
    m_gr = (~upper) * np.exp(-((x - P.HALF_TRACK) / 0.9) ** 2) * smooth(0.45, 0.9, xi) * \
        smooth(0.4, 0.8, streak)
    T.col = mix(T.col, np.array([0.22, 0.21, 0.2]), 0.55 * m_ex)
    T.col = mix(T.col, np.array([0.35, 0.33, 0.3]), 0.35 * m_gr)
    T.rough += 0.2 * (m_ex + m_gr)
    # flap trailing-edge streaks on the upper surface
    m_up = upper * smooth(0.55, 1.0, xi) * smooth(0.55, 0.85, streak) * inb
    T.col = mix(T.col, np.array([0.45, 0.45, 0.45]), 0.18 * m_up)
    return T


def tail(res=2048):
    h = w = res
    T = TexSet("tail", h, w)
    v = (np.arange(h) + 0.5) / h
    u = (np.arange(w) + 0.5) / w
    U, V = np.meshgrid(u, v)
    upper = V >= 0.5
    xi = np.where(upper, (V - 0.505) / 0.49, (0.495 - V) / 0.49).clip(0, 1)
    is_fin = U >= 0.5
    noise = fbm(h, w, 8, 16, 7)
    # stabiliser
    hs = P.hstab_spine()
    eh, th, _ = _spine_tables(hs)
    eta_h = ((U - 0.005) / 0.49).clip(0, 1)
    xh = np.interp(eta_h, eh, th["x"])
    # fin
    fs = P.fin_spine()
    ef, tf, _ = _spine_tables(fs)
    eta_f = ((U - 0.505) / 0.49).clip(0, 1)
    zf = np.interp(eta_f, ef, tf["z"])
    gw = 0.008
    T.col = np.where(is_fin[..., None], TEAL, WING_UP)
    T.col *= (0.975 + 0.04 * noise)[..., None]
    T.rough[:] = np.where(is_fin, 0.2, 0.4) + 0.06 * noise
    # stab leading edge aluminium
    m_le = fill(xi - 0.04, 0.003) * ~is_fin
    T.col = mix(T.col, ALU, m_le)
    T.metal = np.maximum(T.metal, m_le)
    T.rough = np.where(m_le > 0.5, 0.26, T.rough)
    L_ = np.zeros((h, w))
    # elevators
    L_ = np.maximum(L_, groove(xi - 0.70, 0.0025) * ~is_fin * (xh > 0.5) * (xh < 6.0))
    for xs in (0.5, 3.3, 6.0):
        L_ = np.maximum(L_, groove(xh - xs, gw) * ~is_fin * (xi > 0.7))
    # rudder
    L_ = np.maximum(L_, groove(xi - 0.68, 0.0025) * is_fin * (zf > 5.75) * (zf < 11.55))
    for zs in (5.75, 8.6, 11.55):
        L_ = np.maximum(L_, groove(zf - zs, gw) * is_fin * (xi > 0.68))
    for xr in (0.15, 0.6):
        L_ = np.maximum(L_, 0.25 * groove(xi - xr, 0.0018))
    T.height -= L_
    T.col *= (1 - 0.12 * L_)[..., None]
    # fin tip cap and a lighter teal sweep for a generic livery accent
    m_tip = smooth(11.45, 11.5, zf) * is_fin
    T.col = mix(T.col, TEAL * 0.8, m_tip)
    sweep = is_fin * fill(np.abs((zf - 5.6) - 3.2 * xi - 0.2) - 0.18, 0.02) * (zf < 9.5)
    T.col = mix(T.col, WHITE, 0.9 * sweep)
    return T


# ------------------------------------------------------------------ nacelle
def nacelle(h=1024, w=2048):
    T = TexSet("nacelle", h, w)
    prof = P.nacelle_profile()
    seg = [0.0]
    for p, q in zip(prof[:-1], prof[1:]):
        seg.append(seg[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    tpar = np.array([0.005 + 0.79 * s_ / seg[-1] for s_ in seg])
    a_of = np.array([p[0] for p in prof])
    part_idx = np.array([P_ for P_ in range(len(prof))])
    names = [p[2] for p in prof]
    u = (np.arange(w) + 0.5) / w
    v = (np.arange(h) + 0.5) / h
    U, V = np.meshgrid(u, v)
    phi = 2 * math.pi * V
    is_spin = U > 0.80
    idx = np.clip(np.searchsorted(tpar, U) - 1, 0, len(prof) - 1)
    part = np.array(names)[idx]
    a = np.interp(U, tpar, a_of)
    noise = fbm(h, w, 6, 24, 3)

    def m(name):
        return (part == name) & ~is_spin

    col = np.zeros((h, w, 3))
    rough = np.full((h, w), 0.3)
    metal = np.zeros((h, w))
    for name, c, r_, mt in (("hubdisk", (0.05, 0.05, 0.055), 0.6, 0.0),
                            ("liner", (0.42, 0.43, 0.44), 0.7, 0.0),
                            ("lip", (0.82, 0.83, 0.85), 0.16, 1.0),
                            ("cowl", WHITE, 0.2, 0.0),
                            ("bypass", (0.10, 0.10, 0.11), 0.6, 0.0),
                            ("core", (0.52, 0.53, 0.55), 0.38, 1.0),
                            ("nozzle", (0.25, 0.24, 0.23), 0.5, 1.0),
                            ("plug", (0.30, 0.28, 0.26), 0.45, 1.0)):
        mm = m(name)
        col[mm] = c
        rough[mm] = r_
        metal[mm] = mt
    # lip -> cowl transition is the lip end; the liner/lip boundary stays sharp
    col *= (0.97 + 0.05 * noise)[..., None]
    hgt = np.zeros((h, w))
    # cowl panel lines: fan cowl / thrust reverser split, top hinge, bottom latch line
    cowl = m("cowl")
    L_ = np.zeros((h, w))
    for aj in (0.30, 1.55):
        L_ = np.maximum(L_, groove(a - aj, 0.006) * cowl)
    for pj in (math.pi / 2 - 0.25, math.pi / 2 + 0.25, 3 * math.pi / 2):
        L_ = np.maximum(L_, groove(phi - pj, 0.006) * cowl * (a > 0.3))
    hgt -= L_
    col *= (1 - 0.12 * L_)[..., None]
    # soot: core cowl rear, nozzle, plug; and a light grime band on the lower cowl rear
    streak = fbm(h, w, 60, 5, 9)
    core = m("core") | m("nozzle") | m("plug")
    m_s = core * smooth(2.9, 3.95, a) * (0.5 + 0.5 * smooth(0.3, 0.8, streak))
    col = mix(col, np.array([0.10, 0.095, 0.09]), 0.7 * m_s)
    rough += 0.2 * m_s
    m_low = cowl * smooth(2.2, 2.9, a) * np.exp(-((phi - 3 * math.pi / 2) / 0.9) ** 2)
    col = mix(col, np.array([0.40, 0.38, 0.35]), 0.25 * m_low * smooth(0.3, 0.7, streak))
    # spinner: titanium grey with a white spiral mark
    t_sp = ((U - 0.81) / 0.185).clip(0, 1)
    spiral = (np.mod(phi / (2 * math.pi) + 1.4 * t_sp, 1.0) < 0.07) & (t_sp > 0.08) & (t_sp < 0.85)
    col[is_spin] = (0.30, 0.31, 0.32)
    rough[is_spin] = 0.3
    metal[is_spin] = 1.0
    sm = is_spin & spiral
    col[sm] = (0.92, 0.92, 0.92)
    metal[sm] = 0.0
    rough[sm] = 0.35
    T.col, T.rough, T.metal, T.height = col, rough, metal, hgt
    return T


# ------------------------------------------------------------------ IO (Blender)
def save_set(T, out_dir, strength=(6.0, 6.0), suffix=""):
    import bpy
    col, nrm, mr = T.maps(*strength)
    paths = {}
    for kind, arr, cs, fmt, ext in (("color", col, "sRGB", "JPEG", "jpg"),
                                    ("nrm", nrm, "Non-Color", "PNG", "png"),
                                    ("mr", mr, "Non-Color", "PNG", "png")):
        name = f"T_{T.name}_{kind}{suffix}"
        img = bpy.data.images.get(name)
        if img is not None:
            bpy.data.images.remove(img)
        img = bpy.data.images.new(name, T.w, T.h, alpha=False)
        img.colorspace_settings.name = cs
        rgba = np.concatenate([arr, np.ones((T.h, T.w, 1))], axis=-1).astype(np.float32)
        img.pixels.foreach_set(rgba.ravel())
        path = os.path.join(out_dir, f"{name}.{ext}")
        img.filepath_raw = path
        img.file_format = fmt
        if fmt == "JPEG":
            try:
                img.save(filepath=path, quality=90)
            except TypeError:
                img.save()
        else:
            img.save()
        img.reload()
        paths[kind] = img
    return paths
