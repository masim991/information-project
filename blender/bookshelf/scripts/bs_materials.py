"""Procedural materials. Book materials are evaluated in atlas UV space so the same
shader can be baked 1:1 into the web textures."""
import bpy
from bs_common import NB, new_material, srgb_hex_to_linear, HEROES

# filler atlas layout (shared with the mesh UV generator)
FILL_COLS, FILL_ROWS = 8, 4
FILL_V0, FILL_CELL_H = 0.16, 0.21
FILL_PAGES = (0.0, 0.0, 1.0, 0.12)
FILL_HBAND = (0.0, 0.12, 1.0, 0.04)
FILL_SPINE = (0.40, 0.60)

HERO_SPINE = (0.42, 0.58)
HERO_BANDS = (0.22, 0.38, 0.54)


def fill_cell_rect(ci, cj):
    return (ci / FILL_COLS, FILL_V0 + cj * FILL_CELL_H, 1.0 / FILL_COLS, FILL_CELL_H)


def hero_layout(i):
    u0, w = i * 0.2, 0.2
    return {"cover": (u0, 0.40, w, 0.60), "inner": (u0, 0.22, w, 0.18),
            "paper": (u0, 0.10, w, 0.12), "pages": (u0, 0.03, w, 0.07),
            "hband": (u0, 0.0, w, 0.03), "spine": HERO_SPINE}


def fill_layout(ci, cj):
    r = fill_cell_rect(ci, cj)
    return {"cover": r, "inner": r, "paper": FILL_PAGES, "pages": FILL_PAGES,
            "hband": FILL_HBAND, "spine": FILL_SPINE}


# muted cloth / paper palette (linear), roughness per entry
PALETTE = [
    ((0.16, 0.022, 0.018), 0.84), ((0.035, 0.085, 0.05), 0.84), ((0.025, 0.035, 0.10), 0.84),
    ((0.28, 0.18, 0.09), 0.80), ((0.09, 0.11, 0.12), 0.82), ((0.36, 0.22, 0.045), 0.82),
    ((0.022, 0.020, 0.018), 0.78), ((0.55, 0.49, 0.36), 0.62), ((0.11, 0.05, 0.022), 0.82),
    ((0.04, 0.10, 0.10), 0.84), ((0.22, 0.20, 0.18), 0.80), ((0.22, 0.06, 0.05), 0.82),
    ((0.42, 0.40, 0.33), 0.60), ((0.06, 0.05, 0.11), 0.82), ((0.16, 0.15, 0.06), 0.82),
    ((0.40, 0.09, 0.03), 0.80),
]


def _weave(nb, x_m, y_m, pitch=0.00045):
    import math
    k = 2 * math.pi / pitch
    sx = nb.math("SINE", nb.mul(x_m, k))
    sy = nb.math("SINE", nb.mul(y_m, k))
    w = nb.mul(nb.add(nb.math("ABSOLUTE", sx), nb.math("ABSOLUTE", sy)), 0.5)
    return w


def mat_filler_books():
    m = new_material("books_cloth")
    nb = NB(m)
    uvv = nb.uv("UVMap")
    u, v, _ = nb.sep(uvv)
    # cell coordinates
    cu = nb.mul(u, FILL_COLS)
    cvv = nb.math("DIVIDE", nb.sub(v, FILL_V0), FILL_CELL_H)
    ci, cj = nb.floor(cu), nb.floor(cvv)
    ul, vl = nb.frac(cu), nb.frac(cvv)
    cell = nb.xyz(ci, cj, 0.0)
    w1 = nb.white(cell)
    w2 = nb.white(nb.xyz(nb.add(ci, 17.0), nb.add(cj, 31.0), 5.0))
    r1 = w1.outputs["Value"]
    r2, r3, r4 = nb.sepc(w1.outputs["Color"])
    r5, r6, r7 = nb.sepc(w2.outputs["Color"])
    n = len(PALETTE)
    stops = [(i / n, c) for i, (c, _) in enumerate(PALETTE)]
    base = nb.ramp(r1, stops, "CONSTANT")
    rstops = [(i / n, (r, r, r)) for i, (_, r) in enumerate(PALETTE)]
    rough_c = nb.sepc(nb.ramp(r1, rstops, "CONSTANT"))[0]
    # per-cell brightness / hue jitter
    hsv = nb.node("ShaderNodeHueSaturation")
    nb.set(hsv.inputs["Color"], base)
    nb.set(hsv.inputs["Hue"], nb.add(0.48, nb.mul(r2, 0.04)))
    nb.set(hsv.inputs["Saturation"], nb.add(0.8, nb.mul(r3, 0.35)))
    nb.set(hsv.inputs["Value"], nb.add(0.8, nb.mul(r4, 0.4)))
    col = hsv.outputs[0]
    # metres in the cell (approx.)
    x_m, y_m = nb.mul(ul, 0.45), nb.mul(vl, 0.27)
    weave = _weave(nb, x_m, y_m)
    slub = nb.noise(nb.xyz(nb.mul(x_m, 60.0), nb.mul(y_m, 900.0), r1), 1.0, 2.0).outputs["Fac"]
    mottle = nb.noise(nb.xyz(nb.mul(x_m, 8.0), nb.mul(y_m, 8.0), nb.mul(r2, 10.0)), 1.0, 4.0, 0.6).outputs["Fac"]
    col = nb.mixc(nb.mul(nb.sub(mottle, 0.5), 0.6), col, nb.mixc(1.0, col, (1.5, 1.5, 1.5), "MULTIPLY"), "MIX")
    col = nb.mixc(0.12, col, nb.mixc(weave, (0, 0, 0), (1, 1, 1)), "OVERLAY")
    # spine fading (sun-bleached) and edge rub
    spine = nb.band(ul, FILL_SPINE[0] + 0.005, FILL_SPINE[1] - 0.005)
    faded = nb.mixc(0.25, col, (0.45, 0.40, 0.32))
    col = nb.mixc(nb.mul(spine, nb.mul(r5, 0.45)), col, faded)
    edge_d = nb.math("MINIMUM", vl, nb.sub(1.0, vl))
    rub_n = nb.noise(nb.xyz(nb.mul(u, 400.0), nb.mul(v, 400.0), 0.0), 1.0, 3.0).outputs["Fac"]
    rub = nb.mul(nb.lt(edge_d, 0.012), nb.gt(rub_n, 0.45))
    col = nb.mixc(nb.mul(rub, 0.45), col, (0.55, 0.48, 0.38))
    # spine decorations (per cell flags)
    has_label = nb.gt(r5, 0.45)
    lab = nb.mul(has_label, nb.rect(ul, vl, 0.43, 0.57, 0.035, 0.105))
    txt_n = nb.noise(nb.xyz(nb.mul(ul, 160.0), nb.floor(nb.mul(vl, 140.0)), 3.0), 1.0, 0.0).outputs["Fac"]
    rows = nb.math("MAXIMUM", nb.math("MAXIMUM", nb.band(vl, 0.087, 0.094), nb.band(vl, 0.068, 0.075)),
                   nb.band(vl, 0.049, 0.056))
    txt = nb.mul(nb.mul(nb.mul(rows, nb.gt(txt_n, 0.5)), nb.band(ul, 0.455, 0.545)), lab)
    col = nb.mixc(lab, col, (0.78, 0.75, 0.66))
    col = nb.mixc(nb.mul(txt, 0.85), col, (0.05, 0.05, 0.05))
    has_bands = nb.gt(r6, 0.4)
    gold_b = nb.gt(r7, 0.5)
    bandm = nb.mul(nb.mul(has_bands, spine),
                   nb.math("MAXIMUM", nb.band(vl, 0.885, 0.893), nb.band(vl, 0.903, 0.907)))
    bandm2 = nb.mul(nb.mul(has_bands, spine),
                    nb.math("MAXIMUM", nb.band(vl, 0.10 + 0.03, 0.108 + 0.03), nb.band(vl, 0.118 + 0.03, 0.122 + 0.03)))
    bandm = nb.math("MAXIMUM", bandm, nb.mul(bandm2, nb.lt(r5, 0.45)))
    gold = nb.mul(bandm, gold_b)
    darkb = nb.mul(bandm, nb.sub(1.0, gold_b))
    has_panel = nb.gt(r3, 0.62)
    panel = nb.mul(has_panel, nb.rect(ul, vl, 0.425, 0.575, 0.70, 0.83))
    col = nb.mixc(nb.mul(panel, 0.85), col, nb.mixc(0.6, (0.02, 0.02, 0.02), col, "MULTIPLY"))
    col = nb.mixc(darkb, col, nb.mixc(1.0, col, (0.35, 0.35, 0.35), "MULTIPLY"))
    col = nb.mixc(gold, col, (0.75, 0.55, 0.25))
    # ---- page edges region ----
    pages = nb.lt(v, FILL_PAGES[3])
    pl = nb.noise(nb.xyz(nb.mul(u, 6.0), nb.mul(v, 2200.0), 0.0), 1.0, 1.0).outputs["Fac"]
    age = nb.noise(nb.xyz(nb.mul(u, 3.0), nb.mul(v, 20.0), 1.0), 1.0, 2.0).outputs["Fac"]
    pcol = nb.mixc(age, (0.80, 0.74, 0.58), (0.66, 0.58, 0.42))
    pcol = nb.mixc(nb.mul(nb.smooth(pl, 0.45, 0.7), 0.35), pcol, (0.35, 0.3, 0.22))
    # ---- headbands region ----
    hbm = nb.mul(nb.gt(v, FILL_PAGES[3]), nb.lt(v, FILL_V0))
    stripe = nb.gt(nb.frac(nb.mul(u, 240.0)), 0.5)
    hb_w = nb.white(nb.xyz(nb.floor(nb.mul(u, 6.0)), 3.0, 0.0)).outputs["Color"]
    hb_c = nb.ramp(nb.sepc(hb_w)[0], [(0.0, (0.35, 0.03, 0.03)), (0.4, (0.04, 0.08, 0.2)),
                                       (0.7, (0.1, 0.2, 0.08))], "CONSTANT")
    hcol = nb.mixc(stripe, hb_c, (0.8, 0.75, 0.62))
    col = nb.mixc(pages, col, pcol)
    col = nb.mixc(hbm, col, hcol)
    # roughness / metallic / height
    rough = nb.mixf(lab, rough_c, 0.5)
    rough = nb.mixf(gold, rough, 0.32)
    rough = nb.mixf(pages, rough, 0.88)
    rough = nb.mixf(hbm, rough, 0.75)
    metal = nb.mul(gold, nb.sub(1.0, nb.add(pages, hbm)))
    cover_m = nb.sub(1.0, nb.add(pages, hbm))
    h = nb.add(nb.mul(nb.mul(weave, 0.6), cover_m), nb.mul(nb.mul(slub, 0.4), cover_m))
    h = nb.add(h, nb.mul(lab, 0.5))
    h = nb.add(h, nb.mul(nb.mul(pl, 0.8), pages))
    nb.bsdf(col, rough, metal, height=h, bump_strength=0.18, bump_dist=0.0004,
            extra={"Sheen Weight": nb.mul(cover_m, 0.18), "Sheen Roughness": 0.45})
    return m


def mat_hero(name="hero_cloth", leaf=False):
    m = new_material(name)
    m.use_backface_culling = not leaf
    nb = NB(m)
    u, v, _ = nb.sep(nb.uv("UVMap"))
    cu = nb.mul(u, 5.0)
    ci = nb.floor(cu)
    ul = nb.frac(cu)
    stops = [(i / 5.0, srgb_hex_to_linear(h)) for i, (_, h) in enumerate(HEROES)]
    base = nb.ramp(nb.add(nb.math("DIVIDE", ci, 5.0), 0.01), stops, "CONSTANT")
    # regions
    cover_r = nb.gt(v, 0.40)
    inner_r = nb.mul(nb.gt(v, 0.22), nb.lt(v, 0.40))
    paper_r = nb.mul(nb.gt(v, 0.10), nb.lt(v, 0.22))
    pages_r = nb.mul(nb.gt(v, 0.03), nb.lt(v, 0.10))
    hb_r = nb.lt(v, 0.03)
    vl = nb.math("DIVIDE", nb.sub(v, 0.40), 0.60)
    # ---- outer cloth
    x_m, y_m = nb.mul(ul, 0.55), nb.mul(vl, 0.305)
    weave = _weave(nb, x_m, y_m, 0.0004)
    mottle = nb.noise(nb.xyz(nb.mul(x_m, 10.0), nb.mul(y_m, 10.0), ci), 1.0, 4.0, 0.6).outputs["Fac"]
    col = nb.mixc(nb.mul(nb.sub(mottle, 0.5), 0.35), base, nb.mixc(1.0, base, (1.6, 1.6, 1.6), "MULTIPLY"))
    col = nb.mixc(0.10, col, nb.mixc(weave, (0, 0, 0), (1, 1, 1)), "OVERLAY")
    spine = nb.band(ul, HERO_SPINE[0] + 0.004, HERO_SPINE[1] - 0.004)
    sin_ = nb.band(ul, HERO_SPINE[0] + 0.012, HERO_SPINE[1] - 0.012)
    # gilt: rules near head and tail, band crests, label border
    rules = nb.math("MAXIMUM", nb.band(vl, 0.925, 0.931), nb.band(vl, 0.939, 0.943))
    rules = nb.math("MAXIMUM", rules, nb.math("MAXIMUM", nb.band(vl, 0.057, 0.061), nb.band(vl, 0.069, 0.075)))
    crest = 0.0
    for bz in HERO_BANDS:
        c1 = nb.band(vl, bz - 0.0035, bz + 0.0035)
        c2 = nb.math("MAXIMUM", nb.band(vl, bz - 0.019, bz - 0.016), nb.band(vl, bz + 0.016, bz + 0.019))
        crest = nb.math("MAXIMUM", crest, nb.math("MAXIMUM", c1, c2))
    lab_out = nb.rect(ul, vl, 0.438, 0.562, 0.665, 0.845)
    lab_in = nb.rect(ul, vl, 0.447, 0.553, 0.674, 0.836)
    lab_in2 = nb.rect(ul, vl, 0.450, 0.550, 0.678, 0.832)
    border = nb.mul(nb.sub(lab_out, lab_in), 1.0)
    inner_rule = nb.sub(lab_in, lab_in2)
    gilt = nb.mul(spine, nb.math("MAXIMUM", nb.math("MAXIMUM", rules, crest), border))
    gilt = nb.math("MAXIMUM", gilt, nb.mul(inner_rule, 0.0))
    wear = nb.noise(nb.xyz(nb.mul(u, 300.0), nb.mul(v, 300.0), 2.0), 1.0, 3.0).outputs["Fac"]
    gilt = nb.mul(gilt, nb.gt(wear, 0.36))
    label = nb.mul(spine, lab_in)
    lab_col = nb.mixc(1.0, base, (0.35, 0.33, 0.30), "MULTIPLY")
    col = nb.mixc(label, col, lab_col)
    # blind-stamped border on the front cover (ul < spine start)
    fb = nb.lt(ul, HERO_SPINE[0])
    ulf = nb.math("DIVIDE", ul, HERO_SPINE[0])
    frame_o = nb.rect(ulf, vl, 0.07, 0.93, 0.045, 0.955)
    frame_i = nb.rect(ulf, vl, 0.08, 0.92, 0.052, 0.948)
    blind = nb.mul(fb, nb.sub(frame_o, frame_i))
    col = nb.mixc(nb.mul(blind, 0.5), col, nb.mixc(1.0, col, (0.55, 0.55, 0.55), "MULTIPLY"))
    # edge rub
    edge_d = nb.math("MINIMUM", vl, nb.sub(1.0, vl))
    rubn = nb.noise(nb.xyz(nb.mul(u, 500.0), nb.mul(v, 500.0), 0.0), 1.0, 3.0).outputs["Fac"]
    rub = nb.mul(nb.lt(edge_d, 0.008), nb.gt(rubn, 0.5))
    col = nb.mixc(nb.mul(rub, 0.4), col, nb.mixc(0.5, col, (0.55, 0.5, 0.42)))
    gold = (0.80, 0.56, 0.24)
    col = nb.mixc(gilt, col, gold)
    # ---- endpaper: light tinted laid paper
    ep = nb.mixc(0.18, (0.78, 0.72, 0.58), base)
    laid = nb.gt(nb.frac(nb.mul(v, 900.0)), 0.85)
    ep = nb.mixc(nb.mul(laid, 0.06), ep, (0.3, 0.3, 0.3))
    # ---- paper with faint text rows
    pv = nb.math("DIVIDE", nb.sub(v, 0.10), 0.12)
    row = nb.gt(nb.frac(nb.mul(pv, 34.0)), 0.62)
    words = nb.gt(nb.noise(nb.xyz(nb.mul(ul, 90.0), nb.floor(nb.mul(pv, 34.0)), ci), 1.0, 0.0).outputs["Fac"], 0.47)
    area = nb.rect(ul, pv, 0.14, 0.86, 0.10, 0.90)
    ink = nb.mul(nb.mul(row, words), area)
    pcol = nb.mixc(nb.mul(ink, 0.32), (0.80, 0.76, 0.64), (0.12, 0.11, 0.10))
    # ---- page edges
    pl = nb.noise(nb.xyz(nb.mul(u, 6.0), nb.mul(v, 2600.0), 0.0), 1.0, 1.0).outputs["Fac"]
    ecol = nb.mixc(nb.mul(nb.smooth(pl, 0.45, 0.7), 0.3), (0.80, 0.75, 0.60), (0.4, 0.35, 0.26))
    # ---- headband
    stripe = nb.gt(nb.frac(nb.mul(u, 300.0)), 0.5)
    hcol = nb.mixc(stripe, (0.55, 0.42, 0.18), base)
    col = nb.mixc(inner_r, col, ep)
    col = nb.mixc(paper_r, col, pcol)
    col = nb.mixc(pages_r, col, ecol)
    col = nb.mixc(hb_r, col, hcol)
    gilt_m = nb.mul(gilt, cover_r)
    rough = nb.mixf(gilt_m, 0.78, 0.28)
    rough = nb.mixf(nb.mul(label, cover_r), rough, 0.6)
    rough = nb.mixf(nb.math("MAXIMUM", inner_r, paper_r), rough, 0.85)
    rough = nb.mixf(pages_r, rough, 0.88)
    h = nb.mul(nb.add(nb.mul(weave, 0.5), nb.mul(blind, -1.5)), cover_r)
    h = nb.add(h, nb.mul(gilt_m, -0.6))
    h = nb.add(h, nb.mul(nb.mul(pl, 0.8), pages_r))
    nb.bsdf(col, rough, gilt_m, height=h, bump_strength=0.2, bump_dist=0.0004,
            extra={"Sheen Weight": nb.mul(nb.sub(cover_r, gilt_m), 0.18), "Sheen Roughness": 0.45})
    return m


def _oak_core(nb, edge=False):
    uvv = nb.uv("grain")
    u, v, _ = nb.sep(uvv)
    seed = nb.floor(nb.math("DIVIDE", u, 3.0))
    if edge:
        r = nb.add(nb.mul(v, 420.0), nb.mul(nb.noise(nb.xyz(nb.mul(u, 1.5), v, seed), 1.0, 2.0).outputs["Fac"], 3.0))
    else:
        d1 = nb.noise(nb.xyz(nb.mul(u, 0.9), nb.mul(v, 2.5), seed), 1.0, 2.0, 0.5).outputs["Fac"]
        d2 = nb.noise(nb.xyz(nb.mul(u, 5.0), nb.mul(v, 14.0), seed), 1.0, 2.0).outputs["Fac"]
        r = nb.add(nb.add(nb.mul(v, 38.0), nb.mul(d1, 7.0)), nb.mul(d2, 0.8))
    ring = nb.frac(r)
    late = nb.smooth(ring, 0.62, 0.97)
    early = (0.54, 0.32, 0.13)
    latec = (0.30, 0.155, 0.055)
    col = nb.mixc(nb.mul(late, 0.75), early, latec)
    tone = nb.noise(nb.xyz(nb.mul(u, 0.4), nb.mul(v, 0.8), nb.add(seed, 7.0)), 1.0, 2.0).outputs["Fac"]
    col = nb.mixc(nb.mul(nb.sub(tone, 0.5), 0.5), col, (0.75, 0.48, 0.22))
    pores_n = nb.noise(nb.xyz(nb.mul(u, 25.0), nb.mul(v, 1100.0), seed), 1.0, 2.0).outputs["Fac"]
    pores = nb.mul(nb.smooth(pores_n, 0.6, 0.7), nb.sub(1.0, nb.mul(late, 0.6)))
    col = nb.mixc(nb.mul(pores, 0.55), col, (0.22, 0.11, 0.045))
    # medullary flecks, sparse
    fl = nb.noise(nb.xyz(nb.mul(u, 40.0), nb.mul(v, 160.0), seed), 1.0, 1.0).outputs["Fac"]
    col = nb.mixc(nb.mul(nb.smooth(fl, 0.70, 0.74), 0.25), col, (0.75, 0.52, 0.27))
    if edge:
        col = nb.mixc(1.0, col, (0.62, 0.55, 0.5), "MULTIPLY")
    rough = nb.add(0.36, nb.add(nb.mul(pores, 0.25), nb.mul(tone, 0.08)))
    h = nb.add(nb.mul(pores, -1.0), nb.mul(late, 0.25))
    return col, rough, h


def mat_oak(edge=False):
    m = new_material("oak_edge" if edge else "oak_veneer")
    nb = NB(m)
    col, rough, h = _oak_core(nb, edge)
    nb.bsdf(col, rough, 0.0, height=h, bump_strength=0.12, bump_dist=0.0004)
    return m


def mat_simple(name, color, rough, metal=0.0, noise_scale=0.0, bump=0.0, extra=None):
    m = new_material(name)
    nb = NB(m)
    col = color
    h = None
    if noise_scale > 0:
        tc = nb.node("ShaderNodeTexCoord").outputs["Object"]
        n = nb.noise(tc, noise_scale, 6.0, 0.6)
        col = nb.mixc(nb.mul(nb.sub(n.outputs["Fac"], 0.5), 0.6), color,
                      tuple(min(1, c * 1.5) for c in color))
        h = n.outputs["Fac"]
    nb.bsdf(col, rough, metal, height=h, bump_strength=bump, bump_dist=0.001, extra=extra)
    return m


def mat_carpet():
    m = new_material("env_carpet")
    nb = NB(m)
    tc = nb.node("ShaderNodeTexCoord").outputs["Object"]
    fib = nb.noise(tc, 900.0, 2.0).outputs["Fac"]
    mot = nb.noise(tc, 3.0, 4.0).outputs["Fac"]
    col = nb.mixc(mot, (0.055, 0.045, 0.035), (0.085, 0.065, 0.048))
    col = nb.mixc(nb.mul(fib, 0.4), col, (0.03, 0.035, 0.03))
    nb.bsdf(col, 0.95, 0.0, height=fib, bump_strength=0.35, bump_dist=0.002)
    return m


def mat_brass():
    m = new_material("brass")
    nb = NB(m)
    tc = nb.node("ShaderNodeTexCoord").outputs["Object"]
    br = nb.noise(tc, 300.0, 2.0).outputs["Fac"]
    nb.bsdf((0.78, 0.56, 0.28), nb.add(0.26, nb.mul(br, 0.1)), 1.0)
    return m
