"""Re-import bookshelf.glb into an empty scene and render it (EEVEE) to check the baked
textures and the pull_support clip as a web engine would see them.
blender -b --factory-startup -P check_glb_render.py -- <out_dir>"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bs_common as C

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=C.GLB)
sc = bpy.context.scene
names = [a.name for a in bpy.data.actions]
print("ACTIONS", names)
# activate pull_support on its objects
act = next((a for a in bpy.data.actions if a.name.startswith("pull_support")), None)
for o in sc.objects:
    if o.name.startswith("book_support") and act:
        ad = o.animation_data_create()
        ad.action = act
        for s in act.slots:
            if s.name_display == o.name:
                ad.action_slot = s
    elif o.animation_data:
        o.animation_data.action = None
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.6, 0.55, 0.5, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
ld = bpy.data.lights.new("key", "SUN")
ld.energy = 3.0
ld.angle = math.radians(8)
lo = bpy.data.objects.new("key", ld)
lo.rotation_euler = (math.radians(55), 0, math.radians(-50))
sc.collection.objects.link(lo)
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1000, 625
sc.view_settings.view_transform = "AgX"
cd = bpy.data.cameras.new("c")
cam = bpy.data.objects.new("c", cd)
sc.collection.objects.link(cam)
sc.camera = cam
fps = sc.render.fps
for name, loc, tgt, lens, frame in (("glb_front", (0, -4.0, 1.1), (0, 0, 1.05), 35, 0),
                                     ("glb_book", (0.42, -1.62, 1.36), (-0.13, -0.36, 1.07), 50, 49)):
    cd.lens = lens
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.frame_set(frame)
    sc.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)
