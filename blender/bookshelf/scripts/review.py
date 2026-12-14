"""Review sheets (bx_review). blender -b bookshelf.blend -P review.py -- <stage> [anim]"""
import os
import sys

import bpy

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bs_common as C
sys.path.append(os.path.join(C.SKILLS, "blender-expert", "scripts"))
import bx_review

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
stage = argv[0] if argv else "stage"
out = os.path.join(C.REVIEW, stage)
objs = [o for c in ("Shelf", "FillerBooks", "HeroBooks") for o in bpy.data.collections[c].objects]
print("SHEET", bx_review.review(objs, out, views=("front", "right", "threequarter", "low"),
                                modes=("silhouette", "matcap", "wire"), res=700))
hero = [o for o in bpy.data.collections["HeroBooks"].objects]
print("SHEET", bx_review.review(objs, out + "_heroes", views=("front", "threequarter", "top"),
                                modes=("matcap", "wire"), res=700,
                                focus=((0.0, -0.1, 1.05), 0.2)))
if "anim" in argv:
    # Workbench frame strip of pull_support through cam_book
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_shadows = True
    sc.render.resolution_x, sc.render.resolution_y = 640, 400
    sc.camera = bpy.data.objects["cam_book"]
    paths = []
    for f in (1, 12, 20, 26, 32, 38, 44, 48, 52, 61):
        sc.frame_set(f)
        p = os.path.join(out + "_anim", f"f{f:02d}.png")
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    print("SHEET", bx_review._tile(paths, 2, 5, os.path.join(out + "_anim", "anim_strip.png"),
                                   [f"frame {os.path.basename(p)[1:3]}" for p in paths]))
