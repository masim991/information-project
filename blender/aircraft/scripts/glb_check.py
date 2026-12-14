"""Swap the Aircraft collection for a re-import of aircraft.glb and save review/glb_check.blend,
so render_shot.py can render the exported asset under the same light (glb vs source check)."""
import os
import bpy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
coll = bpy.data.collections["Aircraft"]
for o in list(coll.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "aircraft.glb"))
n = 0
for o in list(bpy.context.selected_objects):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o)
    n += 1
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in coll.objects if o.type == "MESH")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "review", "glb_check.blend"))
print("RESULT imported", n, "objects", tris, "tris")
