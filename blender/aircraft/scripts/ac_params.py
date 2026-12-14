"""Shared dimensions and shape functions for the narrow-body airliner (A320ceo proportions).

Blender frame: X = starboard (right wing +X), Y = forward (nose +Y), Z = up, metres.
Origin = ground point under the fuselage at the main-gear axle station.
s = distance aft of the nose tip, y = Y_NOSE - s.
glTF export (+Y up) maps Blender +Y to glTF -Z, so the nose points -Z there.
"""
import math
import numpy as np

L = 37.57                 # overall length (nose tip to APU exhaust)
S_NOSE_GEAR = 5.07        # nose gear station
S_MAIN_GEAR = S_NOSE_GEAR + 12.64   # wheelbase 12.64 m -> 17.71
Y_NOSE = S_MAIN_GEAR      # main gear at y = 0
HALF_TRACK = 7.59 / 2     # main gear track 7.59 m

# fuselage cylinder: width 3.95, height 4.14
FUS_W = 3.95 / 2
Z_BOT = 1.78
Z_TOP = Z_BOT + 4.14
Z_C = (Z_BOT + Z_TOP) / 2
Z_TIP = 3.30              # nose tip height
S_TAIL0 = 24.0            # start of the tail cone
Z_TAIL_BOT = 4.60
Z_TAIL_TOP = 5.20
W_TAIL_END = 0.30


def y_of(s):
    return Y_NOSE - s


def _g(x, a, b):
    """0 -> 1 rounded rise (superellipse), flat after x = 1."""
    x = np.clip(x, 0.0, 1.0)
    return (1.0 - (1.0 - x) ** a) ** (1.0 / b)


def fus_profile(s):
    """(z_top, z_bot, half_width) of the fuselage at station s (vectorised)."""
    s = np.asarray(s, dtype=float)
    zt = Z_TIP + (Z_TOP - Z_TIP) * _g(s / 7.2, 2.6, 2.0)
    zb = Z_TIP - (Z_TIP - Z_BOT) * _g(s / 4.2, 2.2, 2.0)
    w = FUS_W * _g(s / 5.4, 2.3, 2.0)
    t = np.clip((s - S_TAIL0) / (L - S_TAIL0), 0.0, 1.0)
    tail = s > S_TAIL0
    zb_t = Z_BOT + (Z_TAIL_BOT - Z_BOT) * t ** 1.45
    zt_t = Z_TOP - (Z_TOP - Z_TAIL_TOP) * t ** 2.2
    w_t = W_TAIL_END + (FUS_W - W_TAIL_END) * (1.0 - t ** 2.0) ** 0.85
    zt = np.where(tail, zt_t, zt)
    zb = np.where(tail, zb_t, zb)
    w = np.where(tail, w_t, w)
    return zt, zb, w


def fus_point(s, phi_signed):
    """Surface point for station s and ring angle (0 = top, +pi/2 = starboard, pi = bottom)."""
    zt, zb, w = fus_profile(s)
    zc = 0.5 * (zt + zb)
    ht, hb = zt - zc, zc - zb
    c = np.cos(phi_signed)
    h = np.where(c >= 0, ht, hb)
    x = w * np.sin(phi_signed)
    z = zc + h * c
    return x, z


def fus_stations():
    st = list(7.0 * (np.arange(0, 41) / 40.0) ** 2.0)            # nose, dense at tip
    st += list(np.linspace(7.0, S_TAIL0, 50)[1:])                 # constant section
    st += list(np.linspace(S_TAIL0, L, 56)[1:])                   # tail cone
    st = sorted(set(round(v, 5) for v in st) | {round(L / 2, 5)})
    return np.array(st)


# ---------------------------------------------------------------- wing
W_S0 = 12.0                    # root leading edge station at the centerline
W_LE_SWEEP = math.radians(28.5)
W_KINK = 6.3
W_TIP = 17.05                  # 34.10 m span without sharklets
W_DIHEDRAL = math.radians(5.0)
W_Z0 = 2.55                    # chord-plane height at the centerline
W_CHORDS = ((0.0, 7.5), (W_KINK, 4.3), (W_TIP, 1.5))
W_TC = ((0.0, 0.15), (W_KINK, 0.12), (W_TIP, 0.10))
W_TWIST = ((0.0, 3.0), (W_KINK, 1.2), (W_TIP, -1.5))   # degrees, nose up +
SH_TOP_Z_ABOVE = 2.40          # sharklet height above the tip chord plane
SH_TIP_X = 17.89               # 35.80 m span with sharklets


def _interp(x, table):
    xs, vs = zip(*table)
    return float(np.interp(x, xs, vs))


def wing_le_s(x):
    return W_S0 + x * math.tan(W_LE_SWEEP)


def wing_chord(x):
    return _interp(x, W_CHORDS)


def wing_plane_z(x):
    return W_Z0 + x * math.tan(W_DIHEDRAL)


def wing_spine():
    """Stations along the right wing + sharklet: list of dicts with spine point (x, z),
    unit tangent (tx, tz), LE station, chord, t/c, twist (deg), camber."""
    out = []
    xs = [0.6, 1.4, 1.98, 2.8, 3.8, 4.8, 5.4, 5.75, 6.1, 6.3, 7.0, 7.8, 8.6, 9.4, 10.2,
          11.0, 11.8, 12.6, 13.4, 14.2, 15.0, 15.7, 16.3, 16.75, 17.05]
    t = (math.cos(W_DIHEDRAL), math.sin(W_DIHEDRAL))
    for x in xs:
        out.append(dict(x=x, z=wing_plane_z(x), tx=t[0], tz=t[1], s_le=wing_le_s(x),
                        chord=wing_chord(x), tc=_interp(x, W_TC), twist=_interp(x, W_TWIST),
                        camber=0.018))
    # sharklet: arc from the dihedral to 80 deg, then a straight canted blade
    tip = out[-1]
    R = 0.55
    a0, a1 = W_DIHEDRAL, math.radians(80.0)
    cx = tip["x"] - R * math.sin(a0)
    cz = tip["z"] + R * math.cos(a0)
    te_tip = tip["s_le"] + tip["chord"]
    n_arc = 7
    arc = []
    for i in range(1, n_arc + 1):
        a = a0 + (a1 - a0) * i / n_arc
        arc.append((cx + R * math.sin(a), cz - R * math.cos(a), math.cos(a), math.sin(a)))
    p1x, p1z = arc[-1][0], arc[-1][1]
    top_z = tip["z"] + SH_TOP_Z_ABOVE
    d = (math.cos(a1), math.sin(a1))
    length = (top_z - p1z) / d[1]
    blade = []
    n_bl = 7
    for i in range(1, n_bl + 1):
        f = i / n_bl
        blade.append((p1x + d[0] * length * f, p1z + d[1] * length * f, d[0], d[1]))
    pts = arc + blade
    # path length parameter for chord taper
    seg = [0.0]
    px, pz = tip["x"], tip["z"]
    for (x, z, _, _) in pts:
        seg.append(seg[-1] + math.hypot(x - px, z - pz))
        px, pz = x, z
    total = seg[-1]
    for i, (x, z, tx, tz) in enumerate(pts):
        f = seg[i + 1] / total
        chord = 1.5 - (1.5 - 0.36) * (f ** 0.85)
        te = te_tip + 0.22 * f            # trailing edge raked slightly aft
        out.append(dict(x=x, z=z, tx=tx, tz=tz, s_le=te - chord, chord=chord,
                        tc=0.10 - 0.02 * f, twist=-1.5 * (1 - f), camber=0.018 * (1 - f)))
    return out


# ---------------------------------------------------------------- tails
H_S0 = 32.0                    # stabiliser root LE at the centerline
H_SWEEP = math.radians(32.0)
H_HALF = 12.45 / 2
H_Z0 = 4.56
H_DIHEDRAL = math.radians(6.0)
H_CHORDS = ((0.0, 3.9), (H_HALF, 1.35))

V_ZROOT = 5.6                  # fin reference root height
V_S_LE_ROOT = 29.6
V_SWEEP = math.radians(41.0)
V_TIP_Z = 11.76                # overall height
V_CHORDS = ((5.0, 6.45), (V_ZROOT, 6.0), (V_TIP_Z, 2.1))


def hstab_spine():
    out = []
    t = (math.cos(H_DIHEDRAL), math.sin(H_DIHEDRAL))
    for x in np.linspace(0.3, H_HALF, 16):
        c = _interp(x, H_CHORDS)
        out.append(dict(x=float(x), z=H_Z0 + x * math.tan(H_DIHEDRAL), tx=t[0], tz=t[1],
                        s_le=H_S0 + x * math.tan(H_SWEEP), chord=c,
                        tc=0.10 - 0.012 * x / H_HALF, twist=-1.0, camber=0.0))
    return out


def fin_spine():
    out = []
    for z in np.linspace(5.0, V_TIP_Z, 18):
        c = _interp(z, V_CHORDS)
        out.append(dict(x=0.0, z=float(z), tx=0.0, tz=1.0,
                        s_le=V_S_LE_ROOT + (z - V_ZROOT) * math.tan(V_SWEEP), chord=c,
                        tc=0.11 - 0.02 * (z - 5.0) / (V_TIP_Z - 5.0), twist=0.0, camber=0.0))
    return out


# ---------------------------------------------------------------- engine (CFM56-5 style)
ENG_X = 5.75
ENG_Z = 1.75
ENG_S0 = 11.0                  # intake highlight station


def nacelle_profile():
    """Lathe profile (a = metres aft of the intake highlight, r) from the hub disk behind
    the fan, forward along the intake, round the lip, aft along the cowl, into the bypass
    exit, over the core cowl to the plug tip. Returns list of (a, r, part)."""
    P = []

    def add(pts, part):
        for a, r in pts:
            P.append((a, r, part))
    add([(1.30, 0.34), (1.30, 0.60), (1.30, 0.85)], "hubdisk")
    add([(1.10, 0.862), (0.90, 0.865), (0.60, 0.866), (0.35, 0.864), (0.17, 0.866)], "liner")
    # lip: rounded half-ellipse from the throat, through the highlight, to the outer cowl
    lip = []
    for i in range(0, 13):
        u = math.pi * i / 12
        lip.append((0.11 - 0.11 * math.sin(u), 0.930 - 0.064 * math.cos(u)))
    add(lip, "lip")
    add([(0.22, 1.035), (0.45, 1.070), (0.80, 1.094), (1.20, 1.102), (1.60, 1.096),
         (2.00, 1.075), (2.35, 1.040), (2.65, 0.990), (2.90, 0.935)], "cowl")
    add([(2.92, 0.915), (2.75, 0.912), (2.45, 0.905), (2.25, 0.85), (2.22, 0.75)], "bypass")
    add([(2.25, 0.665), (2.50, 0.660), (2.90, 0.640), (3.30, 0.590), (3.70, 0.520),
         (3.95, 0.470)], "core")
    add([(3.96, 0.445), (3.88, 0.420), (3.86, 0.380)], "nozzle")
    add([(3.95, 0.360), (4.15, 0.320), (4.35, 0.255), (4.55, 0.170), (4.72, 0.075),
         (4.78, 0.0)], "plug")
    return P


def nacelle_r_outer(a):
    pts = [(p[0], p[1]) for p in nacelle_profile() if p[2] in ("cowl",)]
    pts = [(0.0, 0.93), (0.10, 0.996)] + pts
    return float(np.interp(a, [p[0] for p in pts], [p[1] for p in pts]))


def nacelle_r_core(a):
    pts = [(p[0], p[1]) for p in nacelle_profile() if p[2] == "core"]
    return float(np.interp(a, [p[0] for p in pts], [p[1] for p in pts]))
