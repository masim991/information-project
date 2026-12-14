# 블렌더에서 내보낸 GLB의 텍스처를 WebP(EXT_texture_webp)로 다시 압축해 assets/models/에 쓴다.
# 사용: python -I tools/pack-glb.py   (opencv-python, numpy 필요)
import json
import pathlib
import struct

import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODELS = {name: f'{name}/{name}.glb' for name in ('aircraft', 'documents', 'bookshelf')}
MODELS.update({name: f'env/{name}.glb' for name in ('desk', 'hangar', 'tower')})
# Background textures from blender/env: source, target, longest side.
TEXTURES = [('env2/trees.png', 'trees.webp', 1024), ('env/terrazzo_color.jpg', 'terrazzo.webp', 1024),
            ('env2/canopy.jpg', 'canopy.webp', 1024), ('env2/canopy_height.png', 'canopy-height.webp', 512)]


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
for source, target, size in TEXTURES:
    pixels = cv2.imdecode(np.fromfile(ROOT / 'blender' / source, np.uint8), cv2.IMREAD_UNCHANGED)
    scale = size / max(pixels.shape[:2])
    pixels = cv2.resize(pixels, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    ok, webp = cv2.imencode('.webp', pixels, [cv2.IMWRITE_WEBP_QUALITY, 82])
    assert ok, source
    (ROOT / 'assets' / 'models' / target).write_bytes(webp.tobytes())
    print(f'{target}: {pixels.shape[1]}x{pixels.shape[0]}, {len(webp) // 1024} KB')
