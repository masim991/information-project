"""Final review sheet: silhouette / matcap / wire rows x four views of the final meshes,
written to renders/review_sheet.png.

blender -b aircraft.blend --factory-startup --python-exit-code 1 -P final_sheet.py
"""
import os
import shutil
import sys

import bpy

sys.path.append(r"C:\Users\magab\.claude\skills\blender-expert\scripts")
import bx_review  # noqa: E402
from mathutils import Vector  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bx_review.VIEW_DIRS["fq"] = Vector((0.75, 1.0, 0.30)).normalized()
bx_review.VIEW_DIRS["rq"] = Vector((0.8, -1.0, 0.45)).normalized()
bx_review.PERSPECTIVE |= {"fq", "rq"}
objs = [o for o in bpy.data.collections["Aircraft"].all_objects if o.type == "MESH"]
out = os.path.join(ROOT, "review", "final")
sheet = bx_review.review(objs, out, views=("fq", "right", "front", "rq"),
                         modes=("silhouette", "matcap", "wire"), res=800)
shutil.copy(sheet, os.path.join(ROOT, "renders", "review_sheet.png"))
print("RESULT", sheet)
