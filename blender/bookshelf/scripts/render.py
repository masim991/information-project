"""Cycles renders. blender -b bookshelf.blend -P render.py -- <front|angle|book> [pct] [samples] [out]"""
import os
import sys

import bpy

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bs_common as C

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
which = argv[0] if argv else "front"
pct = int(argv[1]) if len(argv) > 1 else 100
spp = int(argv[2]) if len(argv) > 2 else 128
cams = {"front": ("cam_front", "hero_front.png", 1), "angle": ("cam_angle", "angle.png", 1),
        "book": ("cam_book", "book_pulled_open.png", 50)}
cam, fname, frame = cams[which]
out = argv[3] if len(argv) > 3 else os.path.join(C.RENDERS, fname)
sc = bpy.context.scene
sc.camera = bpy.data.objects[cam]
sc.frame_set(frame)
if which == "book":
    # shallow depth of field on the pulled book (lens-like separation from the shelf)
    camo = sc.camera
    bk = bpy.data.objects["book_support"]
    from mathutils import Vector
    centre = bk.matrix_world @ Vector((0.0, -0.118, 0.15))
    camo.data.dof.use_dof = True
    camo.data.dof.focus_distance = (centre - camo.matrix_world.translation).length
    camo.data.dof.aperture_fstop = 4.0
sc.render.resolution_percentage = pct
sc.cycles.samples = spp
sc.cycles.device = "CPU"
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("RENDERED", out)
