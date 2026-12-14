"""Inspect bookshelf.glb without Blender: size, triangles (per instance and unique),
textures (type, pixel size), materials, animations. python verify_glb.py [path]"""
import json
import os
import struct
import sys

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bookshelf.glb")
data = open(path, "rb").read()
magic, ver, length = struct.unpack_from("<III", data, 0)
jlen, jtype = struct.unpack_from("<II", data, 12)
gl = json.loads(data[20:20 + jlen])
blen = struct.unpack_from("<I", data, 20 + jlen)[0]
bin_ = data[28 + jlen:28 + jlen + blen]
acc = gl["accessors"]


def prim_tris(p):
    if "indices" in p:
        return acc[p["indices"]]["count"] // 3
    return acc[p["attributes"]["POSITION"]]["count"] // 3


mesh_tris = [sum(prim_tris(p) for p in m["primitives"]) for m in gl["meshes"]]
inst = sum(mesh_tris[n["mesh"]] for n in gl["nodes"] if "mesh" in n)
print("file_MB", round(os.path.getsize(path) / 1e6, 2))
print("nodes", len(gl["nodes"]), "meshes", len(gl["meshes"]), "tris_unique", sum(mesh_tris), "tris_rendered", inst)


def img_size(b):
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return "png", struct.unpack(">II", b[16:24])
    i = 2
    while i < len(b):
        if b[i] != 0xFF:
            i += 1
            continue
        mk = b[i + 1]
        if mk in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return "jpeg", (w, h)
        i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return "?", None


for im in gl.get("images", []):
    bv = gl["bufferViews"][im["bufferView"]]
    b = bin_[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
    print("image", im.get("name"), img_size(b), round(bv["byteLength"] / 1e6, 2), "MB")
for m in gl["materials"]:
    pbr = m.get("pbrMetallicRoughness", {})
    print("material", m["name"], "double" if m.get("doubleSided") else "single",
          "baseTex" if "baseColorTexture" in pbr else "", "mrTex" if "metallicRoughnessTexture" in pbr else "",
          "normal" if "normalTexture" in m else "", "ext:" + ",".join(m.get("extensions", {}).keys()))
names = {i: n.get("name") for i, n in enumerate(gl["nodes"])}
for a in gl.get("animations", []):
    tg = sorted({names[c["target"]["node"]] for c in a["channels"]})
    mx = max(acc[s["input"]]["max"][0] for s in a["samplers"])
    print("anim", a["name"], "channels", len(a["channels"]), "dur_s", round(mx, 3), tg)
root = [names[i] for i in gl["scenes"][0]["nodes"]][:3]
case = next(n for n in gl["nodes"] if n.get("name") == "bookshelf_case")
print("case_node", case.get("translation"), case.get("rotation"), "root_sample", root)
pos = acc[gl["meshes"][case["mesh"]]["primitives"][0]["attributes"]["POSITION"]]
print("case_bounds", pos["min"], pos["max"])
