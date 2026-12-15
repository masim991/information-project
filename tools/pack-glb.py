# 블렌더에서 내보낸 GLB의 텍스처를 WebP(EXT_texture_webp)로 다시 압축해 assets/models/에 쓴다.
# 사용: python -I tools/pack-glb.py   (opencv-python, numpy 필요)
import json
import pathlib
import struct

import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
# env3: the same models retextured with CC0 photo scans (sources in blender/env3/SOURCES.md).
MODELS = {'aircraft': 'aircraft/aircraft.glb'}
MODELS.update({name: f'env3/{name}.glb' for name in ('documents', 'bookshelf', 'desk', 'hangar', 'tower')})
# Background textures from blender/env: source, target, longest side.
TEXTURES = [('env3/trees.png', 'trees.webp', 1024), ('env/terrazzo_color.jpg', 'terrazzo.webp', 1024),
            ('env2/canopy.jpg', 'canopy.webp', 1024), ('env2/canopy_height.png', 'canopy-height.webp', 512),
            ('env3/asphalt.jpg', 'asphalt.webp', 1024), ('env3/concrete.jpg', 'concrete.webp', 512)]


def read_glb(path):
    data = path.read_bytes()
    assert data[:4] == b'glTF', path
    json_len = struct.unpack_from('<I', data, 12)[0]
    doc = json.loads(data[20:20 + json_len])
    bin_len = struct.unpack_from('<I', data, 20 + json_len)[0]
    return doc, data[28 + json_len:28 + json_len + bin_len]


def pad(chunk, fill):
    return chunk + fill * (-len(chunk) % 4)


def pack(name, source, max_size=1024):
    doc, blob = read_glb(ROOT / 'blender' / source)
    images = {i: img for i, img in enumerate(doc.get('images', []))}
    encoded = {}
    for i, img in images.items():
        view = doc['bufferViews'][img['bufferView']]
        raw = np.frombuffer(blob, np.uint8, view['byteLength'], view.get('byteOffset', 0))
        pixels = cv2.imdecode(raw, cv2.IMREAD_UNCHANGED)
        height, width = pixels.shape[:2]
        detail = any(key in img.get('name', '') for key in ('nrm', 'normal', '_mr', 'orm'))
        # Normal and metal/roughness detail reads fine at half size and halves GPU upload time.
        scale = min(1, (max_size // 2 if detail else max_size) / max(width, height))
        if scale < 1:
            pixels = cv2.resize(pixels, (round(width * scale), round(height * scale)), interpolation=cv2.INTER_AREA)
        normal = 'nrm' in img.get('name', '') or 'normal' in img.get('name', '')
        ok, webp = cv2.imencode('.webp', pixels, [cv2.IMWRITE_WEBP_QUALITY, 92 if normal else 80])
        assert ok, img.get('name')
        encoded[img['bufferView']] = webp.tobytes()
        img['mimeType'] = 'image/webp'

    out = bytearray()
    for index, view in enumerate(doc['bufferViews']):
        chunk = encoded.get(index) or blob[view.get('byteOffset', 0):view.get('byteOffset', 0) + view['byteLength']]
        out += b'\0' * (-len(out) % 4)
        view['byteOffset'] = len(out)
        view['byteLength'] = len(chunk)
        out += chunk
    doc['buffers'] = [{'byteLength': len(out)}]
    for texture in doc.get('textures', []):
        texture['extensions'] = {'EXT_texture_webp': {'source': texture.pop('source')}}
    for key in ('extensionsUsed', 'extensionsRequired'):
        doc[key] = sorted(set(doc.get(key, [])) | {'EXT_texture_webp'})

    text = pad(json.dumps(doc, separators=(',', ':')).encode(), b' ')
    body = pad(bytes(out), b'\0')
    glb = (struct.pack('<III', 0x46546C67, 2, 28 + len(text) + len(body))
           + struct.pack('<II', len(text), 0x4E4F534A) + text
           + struct.pack('<II', len(body), 0x004E4942) + body)
    target = ROOT / 'assets' / 'models' / f'{name}.glb'
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(glb)
    check, _ = read_glb(target)
    assert len(check['bufferViews']) == len(doc['bufferViews'])
    print(f'{name}: {len(glb) // 1024} KB')


for model, source in MODELS.items():
    pack(model, source)
# Surveyed ground: Uint16 heights then Uint8 forest mask on the same 226 x 289 grid (see blender/terrain/SOURCES.md).
heights = (ROOT / 'blender' / 'terrain' / 'heights.bin').read_bytes()
forest = cv2.imdecode(np.fromfile(ROOT / 'blender' / 'terrain' / 'forest.png', np.uint8), cv2.IMREAD_GRAYSCALE)
assert len(heights) == 226 * 289 * 2 and forest.shape == (289, 226)


def built_up():
    """Share of each survey cell covered by buildings, read off the photo: busy, bright, not green; blue roofs too."""
    photo = cv2.imdecode(np.fromfile(ROOT / 'blender' / 'terrain' / 'color.jpg', np.uint8), cv2.IMREAD_COLOR).astype(np.float32)
    blue, green, red = photo[..., 0], photo[..., 1], photo[..., 2]
    gray = photo.mean(2)
    busy = np.sqrt(np.maximum(cv2.blur(gray * gray, (7, 7)) - cv2.blur(gray, (7, 7)) ** 2, 0))
    roofs = ((busy > 22) & (green - np.maximum(red, blue) < 2) & (gray > 85)) | ((blue > red + 12) & (blue > green) & (gray > 80))
    # Opening drops roads and field edges (1-2 px wide); the blur keeps only places where roofs crowd together.
    roofs = cv2.morphologyEx(roofs.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(np.float32)
    return (cv2.blur(roofs, (11, 11)) > .42).astype(np.float32)


def ground_classes(town):
    """512 x 650 land mask for close-range ground detail, from the same photo so it lines up exactly:
    R paddy and field, G forest, B built-up. Water (dark, smooth and bluish in the photo) stays black."""
    size = (512, 650)
    photo = cv2.imdecode(np.fromfile(ROOT / 'blender' / 'terrain' / 'color.jpg', np.uint8), cv2.IMREAD_COLOR).astype(np.float32)
    gray = photo.mean(2)
    busy = np.sqrt(np.maximum(cv2.blur(gray * gray, (9, 9)) - cv2.blur(gray, (9, 9)) ** 2, 0))
    wet = ((gray < 75) & (busy < 7) & (photo[..., 0] >= photo[..., 2] - 4)).astype(np.uint8)
    wet = cv2.morphologyEx(wet, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)).astype(np.float32)
    woods = cv2.resize(forest.astype(np.float32) / 255, size)
    built = cv2.resize(town, size, interpolation=cv2.INTER_AREA)
    dry = 1 - cv2.resize(wet, size, interpolation=cv2.INTER_AREA)
    dry = np.maximum(dry, woods)  # shaded forest is dark and smooth too, but it is not water
    built = np.minimum(built, dry) * (1 - woods)
    fields = dry * (1 - woods) * (1 - built)
    # The airfield is mown grass (the photo there is already painted over), not paddies.
    (x0, y0), (x1, y1) = [((x + 900) / 1800 * size[0], (z + 2000) / 2300 * size[1]) for x, z in ((-185, -1175), (185, -125))]
    fields[int(y0):int(y1), int(x0):int(x1)] = 0
    mask = cv2.GaussianBlur(np.dstack([built, woods, fields]), (0, 0), 1.2)  # BGR order for OpenCV
    ok, webp = cv2.imencode('.webp', np.round(mask * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
    assert ok
    (ROOT / 'assets' / 'models' / 'ground-classes.webp').write_bytes(webp.tobytes())
    print(f'ground-classes.webp: {size[0]}x{size[1]}, {len(webp) // 1024} KB')


# OpenStreetMap building outlines (ODbL), already converted to scene units by blender/buildings/build_buildings.py.
(ROOT / 'assets' / 'models' / 'buildings.bin').write_bytes((ROOT / 'blender' / 'buildings' / 'buildings.bin').read_bytes())
town_photo = built_up()
ground_classes(town_photo)
town = np.round(cv2.resize(town_photo, (226, 289), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)
print(f'terrain.bin: town cells {round((town > 90).mean() * 100, 1)}%')
(ROOT / 'assets' / 'models' / 'terrain.bin').write_bytes(heights + forest.tobytes() + town.tobytes())
for source, target, size in TEXTURES:
    pixels = cv2.imdecode(np.fromfile(ROOT / 'blender' / source, np.uint8), cv2.IMREAD_UNCHANGED)
    scale = size / max(pixels.shape[:2])
    pixels = cv2.resize(pixels, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    ok, webp = cv2.imencode('.webp', pixels, [cv2.IMWRITE_WEBP_QUALITY, 82])
    assert ok, source
    (ROOT / 'assets' / 'models' / target).write_bytes(webp.tobytes())
    print(f'{target}: {pixels.shape[1]}x{pixels.shape[0]}, {len(webp) // 1024} KB')


def ground_photo():
    """Sentinel-2 cloudless 2021 ground photo: clouds painted out, the real airport replaced by plain airfield grass
    (the scene draws its own runway), then levels and a little saturation so it reads in the scene light."""
    image = cv2.imdecode(np.fromfile(ROOT / 'blender' / 'terrain' / 'color.jpg', np.uint8), cv2.IMREAD_COLOR)
    height, width = image.shape[:2]
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    # Cloud is bright, grey and smooth; towns are bright and grey too but full of edges, so they are kept.
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32)
    texture = np.sqrt(np.maximum(cv2.blur(gray * gray, (9, 9)) - cv2.blur(gray, (9, 9)) ** 2, 0))
    cloud = ((hsv[..., 2] > 135) & (hsv[..., 1] < 50) & (texture < 9)).astype(np.uint8) * 255
    cloud = cv2.dilate(cv2.morphologyEx(cloud, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), np.ones((15, 15), np.uint8))
    small = cv2.inpaint(cv2.resize(image, (width // 4, height // 4)), cv2.resize(cloud, (width // 4, height // 4)), 9, cv2.INPAINT_TELEA)
    image = np.where(cloud[..., None] > 0, cv2.resize(small, (width, height), interpolation=cv2.INTER_CUBIC), image)
    pixel = lambda x, z: ((x + 900) / 1800 * width, (z + 2000) / 2300 * height)
    (x0, y0), (x1, y1) = pixel(-160, -1150), pixel(160, -150)
    feather = 70 / 1800 * width
    xs, ys = np.meshgrid(np.arange(width), np.arange(height))
    gap = np.hypot(np.maximum(np.maximum(x0 - xs, xs - x1), 0), np.maximum(np.maximum(y0 - ys, ys - y1), 0))
    weight = np.clip(1 - gap / feather, 0, 1)[..., None]
    rng = np.random.default_rng(7)
    mottling = cv2.GaussianBlur(rng.normal(0, 1, (height, width)).astype(np.float32), (0, 0), 9)
    mottling = mottling / mottling.std() * .06
    ring = (gap > feather) & (gap < 3 * feather) & (cloud == 0)
    # Half the surrounding fields' colour, half airfield grass (BGR), so the strip sits in the season of the photo.
    grass = (np.median(image[ring], axis=0) * .5 + np.array([72, 112, 104]) * .5).astype(np.float32)[None, None] * (1 + mottling[..., None])
    image = image.astype(np.float32) * (1 - weight) + grass * weight
    low, high = np.percentile(image, 1), np.percentile(image, 99.5)
    image = np.clip((image - low) / (high - low) * 235 + 8, 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.15, 0, 255)
    image = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    ok, webp = cv2.imencode('.webp', image, [cv2.IMWRITE_WEBP_QUALITY, 80])
    assert ok and image.shape[:2] == (2617, 2048)
    (ROOT / 'assets' / 'models' / 'terrain.webp').write_bytes(webp.tobytes())
    print(f'terrain.webp: {width}x{height}, {len(webp) // 1024} KB, clouds {round((cloud > 0).mean() * 100, 1)}%')


ground_photo()
