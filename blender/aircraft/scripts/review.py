"""Review sheets of aircraft.blend (optionally a close-up).

blender -b aircraft.blend --factory-startup --python-exit-code 1 -P review.py -- --out DIR
    [--views front,right] [--modes matcap,wire] [--focus x,y,z,r] [--objects a,b] [--res 900]
"""
import sys

import bpy

sys.path.append(r"C:\Users\magab\.claude\skills\blender-expert\scripts")
import bx_review  # noqa: E402
from mathutils import Vector  # noqa: E402

# aircraft-specific views (nose is +Y): front quarter high/low, rear quarter, nose-on
bx_review.VIEW_DIRS.update({
    "fq": Vector((0.75, 1.0, 0.30)).normalized(),
    "fql": Vector((0.9, 1.0, -0.12)).normalized(),
    "rq": Vector((0.8, -1.0, 0.45)).normalized(),
    "nose": Vector((0, 1, 0.02)).normalized(),
})
bx_review.PERSPECTIVE |= {"fq", "fql", "rq"}

argv = sys.argv[sys.argv.index("--") + 1:]
args = dict(zip(argv[::2], argv[1::2]))
coll = bpy.data.collections["Aircraft"]
if "--objects" in args:
    objs = [bpy.data.objects[n] for n in args["--objects"].split(",")]
else:
    objs = [o for o in coll.all_objects if o.type == "MESH"]
focus = None
if "--focus" in args:
    v = [float(c) for c in args["--focus"].split(",")]
    focus = ((v[0], v[1], v[2]), v[3])
sheet = bx_review.review(objs, args["--out"],
                         views=tuple(args.get("--views", "front,right,threequarter,low").split(",")),
                         modes=tuple(args.get("--modes", "matcap").split(",")),
                         res=int(args.get("--res", 900)), focus=focus)
print("SHEET", sheet)
