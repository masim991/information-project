"""Build assets/journey-pen.js: pen-stroke data for the intro title in ko/ja/en.

The hand fonts are filled outlines, so a real "writing" animation needs the pen's path.
For each word this script rasterises the glyph outlines, thins them to a one-pixel
skeleton, traces the skeleton into strokes, orders them roughly the way a person writes
(top-left first for Hangul/kanji, left to right for script) and stores them as SVG paths.
In the page, each stroke is a wide line in an SVG mask that is drawn with
stroke-dashoffset, uncovering the real glyph outline underneath.

Run from the project folder:  python tools/build-pen-title.py
Needs fontTools + brotli (woff2), numpy, scipy and opencv-contrib (cv2.ximgproc).
"""
import io, json, math, re, sys
from pathlib import Path

import cv2
import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
FONTS = {'ko': 'bufs-pen.woff2', 'ja': 'bufs-klee.woff2', 'en': 'bufs-script.woff2'}
# Hand fonts differ in apparent size; this matches each to the page's heading size.
SCALE = {'ko': 1.28, 'ja': 1.0, 'en': 1.12}
# Total writing time per title in ms, so the three languages feel equally paced.
TOTAL = {'ko': 3600, 'ja': 3200, 'en': 3000}
PX = 0.32  # raster pixels per font unit


class Flatten(BasePen):
    def __init__(self, glyphset):
        super().__init__(glyphset)
        self.contours = []

    def _moveTo(self, p):
        self.contours.append([p])

    def _lineTo(self, p):
        self.contours[-1].append(p)

    def _curveToOne(self, p1, p2, p3):
        p0 = self._getCurrentPoint()
        for i in range(1, 11):
            t = i / 10
            m = 1 - t
            self.contours[-1].append((
                m**3 * p0[0] + 3 * m * m * t * p1[0] + 3 * m * t * t * p2[0] + t**3 * p3[0],
                m**3 * p0[1] + 3 * m * m * t * p1[1] + 3 * m * t * t * p2[1] + t**3 * p3[1]))

    def _closePath(self):
        pass

    def _endPath(self):
        pass


def titles():
    src = (ROOT / 'app.js').read_text(encoding='utf-8')
    found = re.findall(r"journeyTitle: '([^']+)'", src)
    return dict(zip(['ko', 'ja', 'en'], found[:3]))


def layout(font, text):
    """Glyph names with x offsets, no shaping (none of these titles needs it)."""
    cmap = font.getBestCmap()
    hmtx = font['hmtx']
    x, out = 0, []
    for ch in text:
        name = cmap[ord(ch)]
        out.append((ch, name, x))
        x += hmtx[name][0]
    return out, x


def nonzero_mask(contours, w, h):
    acc = np.zeros((h, w), np.int16)
    for c in contours:
        pts = np.array(c, np.float64)
        if len(pts) < 3:
            continue
        area = 0.5 * np.sum(pts[:-1, 0] * pts[1:, 1] - pts[1:, 0] * pts[:-1, 1])
        layer = np.zeros((h, w), np.uint8)
        cv2.fillPoly(layer, [np.round(pts * 4).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=2)
        acc += layer.astype(np.int16) * (1 if area > 0 else -1)
    return acc != 0


NEIGH = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def trace(skel):
    """Split a skeleton into pixel paths between endpoints/junctions (plus closed loops)."""
    sk = skel.astype(np.uint8)
    count = cv2.filter2D(sk, -1, np.ones((3, 3), np.float32), borderType=cv2.BORDER_CONSTANT) - sk
    node = (sk == 1) & (count != 2)
    labels, _ = ndimage.label(node, structure=np.ones((3, 3)))
    h, w = sk.shape
    used = np.zeros_like(sk, bool)
    paths = []

    def nbrs(y, x):
        for dy, dx in NEIGH:
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and sk[yy, xx]:
                yield yy, xx

    for y, x in zip(*np.nonzero(node)):
        for ny, nx in nbrs(y, x):
            if node[ny, nx] or used[ny, nx]:
                continue
            path = [(y, x), (ny, nx)]
            used[ny, nx] = True
            cy, cx = ny, nx
            while True:
                nxt = None
                for yy, xx in nbrs(cy, cx):
                    if (yy, xx) == path[-2]:
                        continue
                    if node[yy, xx] and len(path) > 2:
                        nxt = (yy, xx)
                        break
                    if not node[yy, xx] and not used[yy, xx]:
                        nxt = (yy, xx)
                if nxt is None:
                    break
                path.append(nxt)
                if node[nxt]:
                    break
                used[nxt] = True
                cy, cx = nxt
            paths.append({'pts': path, 'a': labels[path[0]], 'b': labels[path[-1]] if node[path[-1]] else 0})
    # Closed loops with no endpoint or junction (an "o" or a ring).
    rest = (sk == 1) & ~node & ~used
    while rest.any():
        y, x = map(int, np.argwhere(rest)[0])
        path = [(y, x)]
        rest[y, x] = False
        cy, cx = y, x
        while True:
            nxt = next(((yy, xx) for yy, xx in nbrs(cy, cx) if rest[yy, xx]), None)
            if nxt is None:
                break
            rest[nxt] = False
            path.append(nxt)
            cy, cx = nxt
        path.append(path[0])
        paths.append({'pts': path, 'a': 0, 'b': 0, 'loop': True})
    return paths, labels


def smooth(pts, k=3):
    p = np.array(pts, np.float64)
    if len(p) <= 2 * k:
        return p
    out = p.copy()
    for i in range(k, len(p) - k):
        out[i] = p[i - k:i + k + 1].mean(0)
    return out


def rdp(p, eps):
    if len(p) < 3:
        return p
    a, b = p[0], p[-1]
    ab = b - a
    n = np.hypot(*ab)
    if n < eps:
        # Closed loop (an ㅇ or an o): split at the far side so it is not collapsed to a dot.
        i = int(np.argmax(np.hypot(*(p - a).T)))
        return np.vstack([rdp(p[:i + 1], eps)[:-1], rdp(p[i:], eps)])
    d = np.abs(ab[0] * (p[:, 1] - a[1]) - ab[1] * (p[:, 0] - a[0])) / n
    i = int(np.argmax(d))
    if d[i] > eps:
        return np.vstack([rdp(p[:i + 1], eps)[:-1], rdp(p[i:], eps)])
    return np.array([a, b])


def word_data(font, lang, word):
    upem = font['head'].unitsPerEm
    os2 = font['OS/2']
    asc, desc = os2.sTypoAscender, -os2.sTypoDescender
    gs = font.getGlyphSet()
    glyphs, adv = layout(font, word)
    pad = 60
    W, H = adv + 2 * pad, asc + desc + 2 * pad
    w, h = int(math.ceil(W * PX)), int(math.ceil(H * PX))

    svg = SVGPathPen(gs, ntos=lambda v: f'{v:.0f}')
    flat = Flatten(gs)
    boxes = []
    for ch, name, x in glyphs:
        # Font y is up; page y is down. Shift so the box starts at (−pad, −pad) in page units.
        m = (1, 0, 0, -1, x + pad, asc + pad)
        gs[name].draw(TransformPen(svg, m))
        n0 = len(flat.contours)
        gs[name].draw(TransformPen(flat, m))
        boxes.append((x + pad, x + pad + font['hmtx'][name][0], n0, len(flat.contours)))
    fill = svg.getCommands()

    raster = [[(px * PX, py * PX) for px, py in c] for c in flat.contours]
    ink = nonzero_mask(raster, w, h)
    soft = cv2.GaussianBlur(ink.astype(np.float32), (5, 5), 0) > .5
    dist = ndimage.distance_transform_edt(soft)
    skel = cv2.ximgproc.thinning(soft.astype(np.uint8) * 255, thinningType=cv2.ximgproc.THINNING_GUOHALL) > 0
    paths, _ = trace(skel)

    # Drop short spurs that hang off a stroke: thinning artefacts, not pen movements.
    radius = float(np.percentile(dist[skel], 75)) if skel.any() else 4
    keep = []
    for p in paths:
        length = len(p['pts'])
        dangling = p['a'] == 0 or p['b'] == 0
        if p.get('loop') or not dangling or length > radius * 1.6:
            keep.append(p)
    paths = keep

    comp, ncomp = ndimage.label(soft, structure=np.ones((3, 3)))
    cjk = lang in ('ko', 'ja')
    strokes = []
    for p in paths:
        pix = np.array(p['pts'], np.float64)  # (row, col)
        xy = np.stack([pix[:, 1], pix[:, 0]], 1)
        widths = dist[pix[:, 0].astype(int), pix[:, 1].astype(int)]
        width = 2 * float(np.percentile(widths, 90)) + 3
        mid = xy[len(xy) // 2]
        cid = int(comp[int(pix[len(pix) // 2, 0]), int(pix[len(pix) // 2, 1])])
        gx = mid[0] / PX
        gi = next((i for i, b in enumerate(boxes) if b[0] <= gx < b[1]), len(boxes) - 1)
        strokes.append({'xy': xy, 'w': width, 'comp': cid, 'glyph': gi, 'a': p['a'], 'b': p['b'], 'loop': p.get('loop', False)})

    def start_first(s):
        """Point each stroke the way a hand moves: down for steep lines, rightward otherwise."""
        a, b = s['xy'][0], s['xy'][-1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        if abs(dx) > abs(dy) * (1.2 if cjk else .6):
            flip = dx < 0
        else:
            flip = dy < 0
        if flip:
            s['xy'] = s['xy'][::-1]
            s['a'], s['b'] = s['b'], s['a']

    # Order: glyph by glyph; inside a glyph, ink component by component (a Hangul jamo,
    # a kanji radical); inside a component follow connected strokes like a moving pen.
    ordered = []
    comp_key = {}
    for s in strokes:
        comp_key.setdefault((s['glyph'], s['comp']), []).append(s['xy'].mean(0))
    gw = {}
    for (gi, cid), pts in comp_key.items():
        c = np.mean(pts, 0)
        x0, x1 = boxes[gi][0] * PX, boxes[gi][1] * PX
        u = (c[0] - x0) / max(x1 - x0, 1)
        v = c[1] / h
        # Latin script is written left to right; Hangul/kanji parts go top-left first.
        gw[(gi, cid)] = (gi, v * 1.0 + u * .5) if cjk else (gi, c[0])
    groups = sorted(gw, key=gw.get)
    if not cjk:
        # In script, the whole joined word is one component; dots and short marks that stand
        # apart (i/j dots) are added after the main stroke, as people do.
        groups = sorted(gw, key=lambda k: (sum(len(s['xy']) for s in strokes if (s['glyph'], s['comp']) == k) < 40 * PX * 3, gw[k]))
    for key in groups:
        todo = [s for s in strokes if (s['glyph'], s['comp']) == key]
        for s in todo:
            start_first(s)
        pos = None
        while todo:
            nxt = None
            if pos is not None:
                best = None
                for s in todo:
                    for rev in (False, True):
                        p0 = s['xy'][-1] if rev else s['xy'][0]
                        d = np.hypot(*(p0 - pos))
                        if d < radius * 2.2 and (best is None or d < best[0]):
                            best = (d, s, rev)
                if best:
                    nxt = best[1]
                    if best[2]:
                        nxt['xy'] = nxt['xy'][::-1]
                    nxt['joined'] = True
            if nxt is None:
                if cjk:
                    nxt = min(todo, key=lambda s: s['xy'][0][1] * 1.0 + s['xy'][0][0] * .55)
                else:
                    nxt = min(todo, key=lambda s: s['xy'][0][0])
            todo = [s for s in todo if s is not nxt]
            ordered.append(nxt)
            pos = nxt['xy'][-1]

    out = []
    for s in ordered:
        p = rdp(smooth(s['xy']), .9) / PX
        if len(p) < 2:
            continue
        d = 'M' + ' '.join(f'{x:.0f} {y:.0f}' for x, y in p)
        length = float(np.sum(np.hypot(*np.diff(p, axis=0).T)))
        out.append({'d': d, 'w': round(s['w'] / PX), 'len': length, 'joined': s.get('joined', False), 'glyph': s['glyph']})
    return {
        'vb': [-pad, -pad, round(W), round(H)],
        'h': round(H / upem, 4),
        'base': round((desc + pad) / upem, 4),
        'fill': fill,
        'strokes': out,
    }


def schedule(words, lang):
    """Turn stroke lengths into delays/durations: steady pen speed, short lifts between strokes."""
    seq = []
    t = 0.0
    for wi, wd in enumerate(words):
        if wi:
            t += 260
        last_glyph = None
        for s in wd['strokes']:
            if seq:
                t += 25 if s['joined'] else (150 if s['glyph'] != last_glyph else 90)
            dur = max(70.0, s['len'] / 1.9)
            seq.append((s, t, dur))
            t += dur
            last_glyph = s['glyph']
    scale = TOTAL[lang] / t
    for s, start, dur in seq:
        s['t'] = [round(start * scale), round(dur * scale)]
        del s['len'], s['joined'], s['glyph']


def main():
    data = {}
    for lang, text in titles().items():
        font = TTFont(ROOT / 'assets' / FONTS[lang])
        parts = [c for c in text] if lang == 'ja' else text.split(' ')
        words = [word_data(font, lang, p) for p in parts]
        schedule(words, lang)
        data[text] = {'lang': lang, 'scale': SCALE[lang], 'space': lang != 'ja', 'words': words}
        print(lang, text, 'strokes', sum(len(w['strokes']) for w in words), file=sys.stderr)
    js = ('// Generated by tools/build-pen-title.py from the subset hand fonts. Do not edit by hand.\n'
          'window.journeyPenTitles = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    (ROOT / 'assets' / 'journey-pen.js').write_text(js, encoding='utf-8')
    print('bytes', len(js.encode('utf-8')), file=sys.stderr)


if __name__ == '__main__':
    main()
