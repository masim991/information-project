# Procedural texture generator (numpy inside Blender, no downloads).
# Every image is computed from code: periodic FFT noise, woven-thread height fields,
# and text rasterised from Blender font outlines. Output: ../textures/*.jpg|png
# Run: blender -b --factory-startup --python-exit-code 1 -P textures.py
import bpy, os, math, random
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "textures")
os.makedirs(OUT, exist_ok=True)
FONTS = "C:/Windows/Fonts/"


# ---------------------------------------------------------------- helpers
def srgb(hexs):
    h = hexs.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def save(arr, name, quality=90):
    """arr: HxWx3 float 0..1, row 0 = top of the image. Raw values are written."""
    h, w = arr.shape[:2]
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = np.clip(arr, 0, 1)
    img = bpy.data.images.new(name, w, h, alpha=False)
    img.colorspace_settings.name = "Non-Color"   # store bytes as given
    img.pixels.foreach_set(np.flipud(rgba).ravel())
    path = os.path.join(OUT, name)
    img.filepath_raw = path
    img.file_format = "JPEG" if name.endswith(".jpg") else "PNG"
    if name.endswith(".jpg"):
        bpy.context.scene.render.image_settings.quality = quality
        img.save(filepath=path, quality=quality)
    else:
        img.save()
    bpy.data.images.remove(img)
    print("TEX", name, w, h, os.path.getsize(path))


def pnoise(h, w, scale, seed, aniso=(1.0, 1.0)):
    """Periodic (tileable) noise: white noise low-passed in the Fourier domain."""
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None] * h / aniso[1]
    fx = np.fft.fftfreq(w)[None, :] * w / aniso[0]
    r = np.sqrt(fx ** 2 + fy ** 2)
    f *= np.exp(-(r / scale) ** 2)
    n = np.real(np.fft.ifft2(f))
    n -= n.min(); n /= max(n.max(), 1e-9)
    return n.astype(np.float32)


def normal_from_height(hgt, strength):
    """Tangent-space normal map (OpenGL / glTF: green = +V). Periodic differences."""
    dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * 0.5
    dv = (np.roll(hgt, 1, 0) - np.roll(hgt, -1, 0)) * 0.5   # row-1 is higher v
    n = np.dstack([-dx * strength, -dv * strength, np.ones_like(hgt)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


def blur(a, r):
    """Cheap separable box blur, edge clamped (r in px)."""
    if r < 1:
        return a
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    out = a
    for ax in (0, 1):
        pad = [(0, 0)] * a.ndim
        pad[ax] = (r, r)
        p = np.pad(out, pad, mode="edge")
        out = np.apply_along_axis(lambda m: np.convolve(m, k, mode="valid"), ax, p)
    return out


def comp(img, mask, color, alpha=1.0):
    m = (np.clip(mask, 0, 1) * alpha)[..., None]
    img[:] = img * (1 - m) + np.asarray(color, np.float32) * m


# ---------------------------------------------------------------- text raster
_font_cache = {}


def _font(path):
    if path not in _font_cache:
        _font_cache[path] = bpy.data.fonts.load(path) if path else None
    return _font_cache[path]


def text_mask(shape, s, x, y, size, font=FONTS + "arial.ttf", align="LEFT", spacing=1.0, ss=3):
    """Coverage mask of string s. x,y = baseline-left (px, y down), size = cap-ish px."""
    H, W = shape
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = s
    cu.size = 1.0
    cu.space_character = spacing
    f = _font(font)
    if f:
        cu.font = f
    cu.align_x = align
    ob = bpy.data.objects.new("t", cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    eo = ob.evaluated_get(dg)
    me = eo.to_mesh()
    me.calc_loop_triangles()
    mask = np.zeros(shape, np.float32)
    if len(me.loop_triangles):
        co = np.array([v.co[:2] for v in me.vertices], np.float32)
        tri = np.array([t.vertices[:] for t in me.loop_triangles], np.int32)
        px = x + co[:, 0] * size
        py = y - co[:, 1] * size
        x0, x1 = int(max(px.min() - 2, 0)), int(min(px.max() + 2, W))
        y0, y1 = int(max(py.min() - 2, 0)), int(min(py.max() + 2, H))
        if x1 > x0 and y1 > y0:
            hm = np.zeros(((y1 - y0) * ss, (x1 - x0) * ss), np.float32)
            P = np.stack([(px - x0) * ss, (py - y0) * ss], 1)
            for a, b, c in tri:
                A, B, C = P[a], P[b], P[c]
                bx0 = int(max(min(A[0], B[0], C[0]), 0)); bx1 = int(min(max(A[0], B[0], C[0]) + 1, hm.shape[1]))
                by0 = int(max(min(A[1], B[1], C[1]), 0)); by1 = int(min(max(A[1], B[1], C[1]) + 1, hm.shape[0]))
                if bx1 <= bx0 or by1 <= by0:
                    continue
                gx, gy = np.meshgrid(np.arange(bx0, bx1) + 0.5, np.arange(by0, by1) + 0.5)
                d = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
                if abs(d) < 1e-9:
                    continue
                w0 = ((B[0] - gx) * (C[1] - gy) - (B[1] - gy) * (C[0] - gx)) / d
                w1 = ((C[0] - gx) * (A[1] - gy) - (C[1] - gy) * (A[0] - gx)) / d
                w2 = 1 - w0 - w1
                inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
                hm[by0:by1, bx0:bx1][inside] = 1.0
            sm = hm.reshape(y1 - y0, ss, x1 - x0, ss).mean(axis=(1, 3))
            mask[y0:y1, x0:x1] = sm
    eo.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    return mask


SYL = ["la", "re", "mi", "to", "na", "ver", "sta", "lor", "en", "ti", "co", "dum", "par",
       "is", "an", "qu", "ex", "am", "per", "sum", "ud", "or", "ne", "fa", "ci", "ra", "lo", "te"]


def fake_words(rng, n):
    ws = []
    for _ in range(n):
        w = "".join(rng.choice(SYL) for _ in range(rng.randint(1, 3)))
        ws.append(w)
    return ws


def fake_line(rng, chars):
    s = ""
    while len(s) < chars:
        s += " ".join(fake_words(rng, 1)) + " "
    return s[:chars].rstrip()


def paragraph(img, rng, x, y, width_px, lh, size, lines, color, font=FONTS + "georgia.ttf", last_short=True):
    cw = size * 0.40
    n = int(width_px / cw)
    for i in range(lines):
        k = n if (i < lines - 1 or not last_short) else int(n * rng.uniform(0.35, 0.7))
        s = fake_line(rng, k)
        if i == 0:
            s = s.capitalize()
        comp(img, text_mask(img.shape[:2], s, x, y + i * lh, size, font=font), color, 0.92)
    return y + lines * lh


def rect(img, x0, y0, x1, y1, color, alpha=1.0):
    m = np.zeros(img.shape[:2], np.float32)
    m[int(y0):int(y1), int(x0):int(x1)] = 1
    comp(img, m, color, alpha)


def frame(img, x0, y0, x1, y1, t, color, alpha=1.0):
    rect(img, x0, y0, x1, y0 + t, color, alpha); rect(img, x0, y1 - t, x1, y1, color, alpha)
    rect(img, x0, y0, x0 + t, y1, color, alpha); rect(img, x1 - t, y0, x1, y1, color, alpha)


def paper_base(h, w, seed, tone="#f3f1ea"):
    base = srgb(tone)
    n = pnoise(h, w, 60, seed) - 0.5
    fib = pnoise(h, w, 400, seed + 1, aniso=(1, 0.4)) - 0.5
    img = np.ones((h, w, 3), np.float32) * base
    img += (n * 0.025 + fib * 0.02)[..., None]
    return img


# ---------------------------------------------------------------- textures
def cloth():
    """Plain-weave linen book cloth. Tile = 512 px = 12.8 mm, 32 threads each way."""
    N, T = 512, 32
    p = N // T
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) + 0.5
    i = np.floor(x / p); fx = (x % p) / p - 0.5
    j = np.floor(y / p); fy = (y % p) / p - 0.5
    rng = np.random.default_rng(7)
    # slub: per-thread thickness that also varies along the thread (periodic)
    th_w = rng.uniform(0.72, 1.0, T)[i.astype(int)] * (0.85 + 0.3 * pnoise(N, N, 3, 11, aniso=(0.05, 1)))
    th_f = rng.uniform(0.72, 1.0, T)[j.astype(int)] * (0.85 + 0.3 * pnoise(N, N, 3, 12, aniso=(1, 0.05)))
    warp_z = 0.5 * np.cos(np.pi * (y / p - 0.5 + i))
    weft_z = -0.5 * np.cos(np.pi * (x / p - 0.5 + j))
    prof_w = np.sqrt(np.clip(1 - (fx / (0.5 * th_w)) ** 2, 0, 1))
    prof_f = np.sqrt(np.clip(1 - (fy / (0.5 * th_f)) ** 2, 0, 1))
    hw = np.where(prof_w > 0, prof_w * 0.6 + warp_z * 0.5, -1)
    hf = np.where(prof_f > 0, prof_f * 0.6 + weft_z * 0.5, -1)
    hgt = np.maximum(hw, hf)
    top_is_warp = hw >= hf
    fuzz = pnoise(N, N, 120, 13)
    hgt = np.maximum(hgt, -0.6) + (fuzz - 0.5) * 0.12
    hgt = (hgt - hgt.min()) / (hgt.max() - hgt.min())
    # colour: deep green, threads differ slightly (heathered linen), gaps darker
    base = srgb("#2f5949")
    tvar_w = rng.normal(1.0, 0.035, T)[i.astype(int)]
    tvar_f = rng.normal(1.0, 0.035, T)[j.astype(int)]
    tv = np.where(top_is_warp, tvar_w, tvar_f * 0.96)
    mott = 0.94 + 0.12 * pnoise(N, N, 4, 14)
    shade = (0.62 + 0.45 * hgt) * tv * mott
    col = base[None, None, :] * shade[..., None]
    # a few lighter fibres
    fib = np.clip((pnoise(N, N, 160, 15) - 0.72) * 6, 0, 1) * hgt
    col = col + fib[..., None] * np.array([0.10, 0.12, 0.10])
    save(col, "cloth_col.jpg", 92)
    save(normal_from_height(hgt, 2.2), "cloth_nrm.png")
    save(np.dstack([hgt] * 3), "cloth_hgt.png")


def endpaper():
    N = 512   # 80 mm tile, laid paper with chain lines
    img = paper_base(N, N, 21, "#e4dcc6")
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    laid = 0.5 + 0.5 * np.cos(2 * np.pi * y / 4.0)          # fine laid lines
    chain = np.exp(-((x % 128) - 64) ** 2 / 3.0)             # chain lines every 20 mm
    img *= (1 - 0.018 * laid - 0.03 * chain)[..., None]
    save(img, "endpaper_col.jpg", 90)


def page_edge():
    """Side of a stack of sheets: v = height, 256 px = 2.56 mm (one sheet = 10 px)."""
    N = 256
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    wob = (pnoise(N, N, 6, 31, aniso=(1, 0.2)) - 0.5) * 3
    ph = ((y + wob) % 10) / 10
    line = np.exp(-((ph - 0.5) ** 2) / 0.004)
    v = 0.93 - 0.20 * line - 0.04 * pnoise(N, N, 30, 32)
    img = np.dstack([v * 0.99, v * 0.975, v * 0.94])
    save(img, "pageedge_col.jpg", 90)


def passport_leather():
    N = 512   # 25.6 mm tile, pebble grain
    n1 = pnoise(N, N, 90, 41)
    n2 = pnoise(N, N, 30, 42)
    hgt = np.clip((n1 - 0.5) * 3 + 0.5, 0, 1) * 0.7 + n2 * 0.3
    base = srgb("#1b2744")
    col = base[None, None] * (0.85 + 0.25 * hgt)[..., None]
    save(col, "passport_col.jpg", 92)
    save(normal_from_height(hgt, 1.2), "passport_nrm.png")


def oak():
    """Oak veneer desk top, 1.40 x 0.80 m, grain along X (u). 2048 x 1170."""
    W, H = 2048, 1170
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    rng = np.random.default_rng(51)
    img = np.zeros((H, W, 3), np.float32)
    hgt = np.zeros((H, W), np.float32)
    leaves = 6                       # veneer leaves run along the length
    lh = H / leaves
    warp_big = pnoise(H, W, 6, 52, aniso=(4, 1)) - 0.5
    warp_small = pnoise(H, W, 40, 53, aniso=(6, 1)) - 0.5
    pores = pnoise(H, W, 700, 54, aniso=(25, 1))
    rays = pnoise(H, W, 260, 55, aniso=(3, 1))
    tone_n = pnoise(H, W, 10, 56, aniso=(3, 1))
    for k in range(leaves):
        sel = (y >= k * lh) & (y < (k + 1) * lh)
        yy = (y - k * lh) if k % 2 == 0 else ((k + 1) * lh - y)    # book-matched leaves
        f = rng.uniform(0.11, 0.15)
        fm = 1 + 0.35 * (pnoise(H, W, 3, 60 + k, aniso=(2, 1)) - 0.5)
        ring = (yy * fm + warp_big * 22 + warp_small * 3 + x * rng.uniform(-0.004, 0.004)) * f
        ph = ring % 1.0
        late = np.clip((ph - 0.62) * 4, 0, 1) ** 1.5         # darker latewood band
        early = np.exp(-((ph - 0.05) ** 2) / 0.003)          # earlywood pore line
        tone = rng.uniform(0.94, 1.06)
        hgt[sel] = (0.5 - 0.12 * early - 0.08 * late)[sel]
        base = srgb("#bf955f") * tone
        dark = srgb("#8a6239") * tone
        c = base[None, None] * (1 - late[..., None] * 0.22) + dark[None, None] * (late[..., None] * 0.22)
        c *= (1 - 0.06 * early)[..., None]
        img[sel] = c[sel]
    pore = np.clip((pores - 0.74) * 8, 0, 1)
    img *= (1 - 0.25 * pore)[..., None]
    hgt -= 0.25 * pore
    fleck = np.clip((rays - 0.80) * 6, 0, 1)                  # medullary ray flecks
    img += fleck[..., None] * np.array([0.06, 0.05, 0.03])
    streak = pnoise(H, W, 300, 57, aniso=(40, 1))
    img *= (0.90 + 0.2 * tone_n)[..., None] * (0.96 + 0.08 * streak)[..., None]
    save(img, "desk_col.jpg", 90)
    hs = hgt[::2, ::2]
    save(normal_from_height(blur(hs, 1), 1.6), "desk_nrm.png")


# --------- printed documents
def letter():
    W, H = 1448, 2048                  # 210 x 297 mm, 6.895 px/mm
    mm = W / 210.0
    rng = random.Random(61)
    img = paper_base(H, W, 62)
    navy = srgb("#1f3557"); ink = srgb("#2a2a2e"); grey = srgb("#6b6b70"); gold = srgb("#b08a3c")
    # letterhead bar
    rect(img, 0, 0, W, 24 * mm, navy)
    rect(img, 0, 24 * mm, W, 25.2 * mm, gold)
    # generic abstract mark: ring + bar (not any real emblem)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy, r = 22 * mm, 12 * mm, 7 * mm
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    comp(img, np.clip(1 - np.abs(d - r) / (0.9 * mm), 0, 1), (1, 1, 1))
    rect(img, cx - 0.6 * mm, cy - 4.5 * mm, cx + 0.6 * mm, cy + 4.5 * mm, (1, 1, 1))
    comp(img, text_mask((H, W), "INTERNATIONAL ADMISSIONS OFFICE", 34 * mm, 11.5 * mm, 5.2 * mm,
                        font=FONTS + "georgiab.ttf", spacing=1.05), (1, 1, 1))
    comp(img, text_mask((H, W), "Office of Student Services  \u00b7  Placeholder Campus", 34 * mm, 17.5 * mm,
                        3.0 * mm, font=FONTS + "georgia.ttf"), (0.85, 0.88, 0.95))
    # address + date
    y = 40 * mm
    for k in range(3):
        comp(img, text_mask((H, W), fake_line(rng, rng.randint(18, 30)), 20 * mm, y + k * 5 * mm, 3.2 * mm,
                            font=FONTS + "georgia.ttf"), grey, 0.9)
    comp(img, text_mask((H, W), "Date: 00 / 00 / 0000", 190 * mm, 40 * mm, 3.2 * mm,
                        font=FONTS + "georgia.ttf", align="RIGHT"), grey, 0.9)
    comp(img, text_mask((H, W), "Ref. No. 0000-00000", 190 * mm, 45 * mm, 3.2 * mm,
                        font=FONTS + "georgia.ttf", align="RIGHT"), grey, 0.9)
    # title
    comp(img, text_mask((H, W), "ADMISSION LETTER", W / 2, 70 * mm, 7.0 * mm, font=FONTS + "georgiab.ttf",
                        align="CENTER", spacing=1.15), navy)
    rect(img, W / 2 - 30 * mm, 73.5 * mm, W / 2 + 30 * mm, 74 * mm, gold)
    comp(img, text_mask((H, W), "Dear Student,", 20 * mm, 86 * mm, 3.6 * mm, font=FONTS + "georgia.ttf"), ink)
    y = 95 * mm
    for nl in (4, 3, 4, 2):
        y = paragraph(img, rng, 20 * mm, y, 170 * mm, 5.4 * mm, 3.4 * mm, nl, ink) + 3.5 * mm
    # details box
    bx0, by0, bx1, by1 = 20 * mm, y + 2 * mm, 190 * mm, y + 34 * mm
    rect(img, bx0, by0, bx1, by1, srgb("#e9edf3"))
    frame(img, bx0, by0, bx1, by1, 0.35 * mm, navy)
    labels = ["PROGRAM", "TERM", "STUDENT ID", "ARRIVAL"]
    for k, lb in enumerate(labels):
        yy0 = by0 + 7 * mm + k * 7 * mm
        comp(img, text_mask((H, W), lb, bx0 + 4 * mm, yy0, 2.8 * mm, font=FONTS + "arialbd.ttf"), navy)
        comp(img, text_mask((H, W), fake_line(rng, rng.randint(12, 26)), bx0 + 40 * mm, yy0, 3.0 * mm,
                            font=FONTS + "georgia.ttf"), ink, 0.9)
    y = by1 + 9 * mm
    y = paragraph(img, rng, 20 * mm, y, 170 * mm, 5.4 * mm, 3.4 * mm, 3, ink)
    # signature
    y += 8 * mm
    comp(img, text_mask((H, W), "Sincerely,", 20 * mm, y, 3.4 * mm, font=FONTS + "georgia.ttf"), ink)
    t = np.linspace(0, 1, 900)
    sx = 22 * mm + t * 45 * mm
    sy = y + 12 * mm - 4 * mm * np.sin(t * 19) * np.exp(-t * 1.5) - 2 * mm * np.sin(t * 5.3)
    sig = np.zeros((H, W), np.float32)
    for a, b in zip(sx.astype(int), sy.astype(int)):
        sig[b - 2:b + 2, a - 2:a + 2] = 1
    comp(img, blur(sig, 1) * 1.4, srgb("#1d2f6b"), 0.9)
    rect(img, 20 * mm, y + 16 * mm, 80 * mm, y + 16.3 * mm, grey)
    comp(img, text_mask((H, W), "Director of Admissions", 20 * mm, y + 21 * mm, 3.0 * mm,
                        font=FONTS + "georgia.ttf"), grey)
    # footer
    rect(img, 20 * mm, 281 * mm, 190 * mm, 281.3 * mm, gold)
    comp(img, text_mask((H, W), fake_line(rng, 80), W / 2, 287 * mm, 2.4 * mm, font=FONTS + "georgia.ttf",
                        align="CENTER"), grey)
    save(img, "letter_col.jpg", 90)


def form(name, seed, title):
    W, H = 1024, 1448
    mm = W / 210.0
    rng = random.Random(seed)
    img = paper_base(H, W, seed)
    ink = srgb("#2c2c30"); grey = srgb("#77777c"); blue = srgb("#2f4a6e")
    comp(img, text_mask((H, W), title, 20 * mm, 26 * mm, 6 * mm, font=FONTS + "arialbd.ttf"), blue)
    rect(img, 20 * mm, 30 * mm, 190 * mm, 31 * mm, blue)
    y = 42 * mm
    for k in range(14):
        comp(img, text_mask((H, W), fake_line(rng, rng.randint(10, 18)).upper(), 20 * mm, y, 2.8 * mm,
                            font=FONTS + "arial.ttf"), grey)
        if seed % 2:
            frame(img, 80 * mm, y - 4 * mm, 86 * mm, y + 2 * mm, 0.3 * mm, ink)
            if rng.random() < 0.6:
                comp(img, text_mask((H, W), "\u2713", 80.5 * mm, y + 1.5 * mm, 6 * mm,
                                    font=FONTS + "segoeui.ttf"), srgb("#1d2f6b"))
            rect(img, 92 * mm, y + 1 * mm, 190 * mm, y + 1.3 * mm, grey)
        else:
            frame(img, 75 * mm, y - 5 * mm, 190 * mm, y + 2 * mm, 0.3 * mm, ink)
            comp(img, text_mask((H, W), fake_line(rng, rng.randint(8, 30)), 78 * mm, y, 3.0 * mm,
                                font=FONTS + "georgiai.ttf"), srgb("#1d2f6b"), 0.85)
        y += 10 * mm
    y = paragraph(img, rng, 20 * mm, y + 6 * mm, 170 * mm, 5 * mm, 3.0 * mm, 6, ink)
    save(img, name, 88)


def boarding():
    W, H = 1024, 414                     # 203 x 82 mm
    mm = W / 203.0
    rng = random.Random(71)
    img = paper_base(H, W, 72, "#f6f5f0")
    teal = srgb("#1e5f74"); ink = srgb("#202024"); grey = srgb("#6d6d72")
    stub = 150 * mm
    rect(img, 0, 0, W, 14 * mm, teal)
    comp(img, text_mask((H, W), "BOARDING PASS", 8 * mm, 9.8 * mm, 6 * mm, font=FONTS + "arialbd.ttf", spacing=1.1), (1, 1, 1))
    comp(img, text_mask((H, W), "BOARDING PASS", stub + 5 * mm, 9.8 * mm, 3.6 * mm, font=FONTS + "arialbd.ttf"), (1, 1, 1))
    # perforation
    for k in range(0, H, 10):
        rect(img, stub - 0.4 * mm, k, stub + 0.4 * mm, k + 5, grey, 0.6)

    def field(lb, val, x, y, s=5.0):
        comp(img, text_mask((H, W), lb, x, y, 2.3 * mm, font=FONTS + "arial.ttf"), grey)
        comp(img, text_mask((H, W), val, x, y + s * mm + 1 * mm, s * mm, font=FONTS + "arialbd.ttf"), ink)
    field("PASSENGER", "STUDENT / NAME", 8 * mm, 22 * mm, 4.2)
    field("FROM", "XXX", 8 * mm, 38 * mm, 9)
    field("TO", "YYY", 50 * mm, 38 * mm, 9)
    comp(img, text_mask((H, W), "\u2192", 33 * mm, 50 * mm, 8 * mm, font=FONTS + "segoeui.ttf"), teal)
    field("FLIGHT", "XX 000", 90 * mm, 38 * mm, 5)
    field("DATE", "00 MON", 120 * mm, 38 * mm, 5)
    field("GATE", "00", 8 * mm, 62 * mm, 5)
    field("BOARDING", "00:00", 35 * mm, 62 * mm, 5)
    field("SEAT", "00A", 68 * mm, 62 * mm, 5)
    field("GROUP", "0", 95 * mm, 62 * mm, 5)
    # stub
    field("FROM / TO", "XXX-YYY", stub + 5 * mm, 25 * mm, 4)
    field("SEAT", "00A", stub + 5 * mm, 42 * mm, 4)
    # barcodes (random, encodes nothing)
    x = stub + 5 * mm
    while x < W - 6 * mm:
        bw = rng.choice([1, 1, 2, 3]) * 1.4
        rect(img, x, 60 * mm, x + bw, 76 * mm, ink)
        x += bw + rng.choice([1, 2, 2, 3]) * 1.4
    q0x, q0y, cell = 122 * mm, 52 * mm, 1.0 * mm
    for a in range(24):
        for b in range(24):
            if rng.random() < 0.5 or (a < 5 and b < 5) or (a < 5 and b > 18) or (a > 18 and b < 5):
                rect(img, q0x + a * cell, q0y + b * cell, q0x + (a + 1) * cell, q0y + (b + 1) * cell, ink)
    save(img, "boarding_col.jpg", 90)


def label():
    W, H = 768, 384                       # 90 x 45 mm paper label
    mm = W / 90.0
    img = paper_base(H, W, 81, "#ece4cf")
    navy = srgb("#22344f")
    frame(img, 3 * mm, 3 * mm, W - 3 * mm, H - 3 * mm, 0.5 * mm, navy)
    frame(img, 4.6 * mm, 4.6 * mm, W - 4.6 * mm, H - 4.6 * mm, 0.25 * mm, navy)
    comp(img, text_mask((H, W), "DEPARTURE", W / 2, 18 * mm, 5.2 * mm, font=FONTS + "georgia.ttf",
                        align="CENTER", spacing=1.3), navy)
    rect(img, W / 2 - 14 * mm, 22 * mm, W / 2 + 14 * mm, 22.3 * mm, navy)
    comp(img, text_mask((H, W), "DOCUMENTS", W / 2, 33 * mm, 7.2 * mm, font=FONTS + "georgiab.ttf",
                        align="CENTER", spacing=1.2), navy)
    save(img, "label_col.jpg", 92)


if __name__ == "__main__":
    import sys
    which = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    jobs = dict(cloth=cloth, endpaper=endpaper, page_edge=page_edge, passport=passport_leather, oak=oak,
                letter=letter, formA=lambda: form("formA_col.jpg", 90, "APPLICATION FORM"),
                formB=lambda: form("formB_col.jpg", 91, "PRE-DEPARTURE CHECKLIST"),
                boarding=boarding, label=label)
    for k, fn in jobs.items():
        if not which or k in which:
            fn()
    print("TEXTURES_DONE")
