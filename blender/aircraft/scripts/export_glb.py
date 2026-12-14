"""Export the Aircraft collection to aircraft.glb (three.js: metres, +Y up, nose -Z,
origin = main-gear ground contact point) and verify the written file.

blender -b aircraft.blend --factory-startup --python-exit-code 1 -P export_glb.py
"""
import json
import os
import struct

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "aircraft.glb")


def main():
    coll = bpy.data.collections["Aircraft"]
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in coll.all_objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = coll.all_objects[0]
    bpy.ops.export_scene.gltf(
        filepath=OUT, export_format="GLB", use_selection=True, export_yup=True,
        export_apply=True, export_image_format="AUTO", export_texcoords=True,
        export_normals=True, export_tangents=False, export_materials="EXPORT",
        export_cameras=False, export_lights=False, export_extras=False,
        export_animations=False)
    # ---- verify: parse the GLB JSON chunk
    data = open(OUT, "rb").read()
    jlen = struct.unpack_from("<I", data, 12)[0]
    gj = json.loads(data[20:20 + jlen])
    tris = 0
    zmin = zmax = ymin = ymax = xmin = xmax = 0.0
    for m in gj["meshes"]:
        for p in m["primitives"]:
            acc = gj["accessors"][p["indices"]]
            tris += acc["count"] // 3
    names = [n.get("name") for n in gj["nodes"]]
    # world bounds from the node translations + accessor bounds (nodes are unrotated)
    def walk(i, off):
        nonlocal xmin, xmax, ymin, ymax, zmin, zmax
        n = gj["nodes"][i]
        t = n.get("translation", [0, 0, 0])
        o = [off[k] + t[k] for k in range(3)]
        if "mesh" in n:
            for p in gj["meshes"][n["mesh"]]["primitives"]:
                a = gj["accessors"][p["attributes"]["POSITION"]]
                xmin, ymin, zmin = (min(v, a["min"][k] + o[k]) for k, v in enumerate((xmin, ymin, zmin)))
                xmax, ymax, zmax = (max(v, a["max"][k] + o[k]) for k, v in enumerate((xmax, ymax, zmax)))
        for c in n.get("children", []):
            walk(c, o)
    for r in gj["scenes"][0]["nodes"]:
        walk(r, [0, 0, 0])
    imgs = [(im.get("name"), im.get("mimeType")) for im in gj.get("images", [])]
    exts = gj.get("extensionsUsed", [])
    res = {"bytes": len(data), "MB": round(len(data) / 1e6, 2), "tris": tris,
           "x": [round(xmin, 2), round(xmax, 2)], "y_up": [round(ymin, 3), round(ymax, 2)],
           "z": [round(zmin, 2), round(zmax, 2)], "images": imgs, "extensions": exts,
           "gear_nodes": [n for n in names if n and (n.startswith("gear") or n.startswith("wheel"))],
           "materials": len(gj.get("materials", []))}
    print("RESULT", json.dumps(res))


main()
