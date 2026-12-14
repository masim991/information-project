"""Stage build: geometry with placeholder materials -> aircraft.blend (+ optional review sheet).

blender -b --factory-startup --python-exit-code 1 -P build.py -- [--review DIR] [--views a,b] [--modes a,b]
"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.append(HERE)
sys.path.append(r"C:\Users\magab\.claude\skills\blender-expert\scripts")
import ac_build  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args = dict(zip(argv[::2], argv[1::2]))
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    mats = ac_build.placeholder_materials()
    obs = ac_build.build_all(mats)
    tris = 0
    for o in obs.values():
        me = o.data
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
    # dimensions check
    import numpy as np
    from mathutils import Vector
    pts = []
    for o in obs.values():
        mw = o.matrix_world
        pts += [mw @ Vector(c) for c in o.bound_box]
    P = np.array(pts)
    dims = {"x_span": float(P[:, 0].max() - P[:, 0].min()),
            "y_len": float(P[:, 1].max() - P[:, 1].min()),
            "z_min": float(P[:, 2].min()), "z_max": float(P[:, 2].max())}
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "aircraft.blend"))
    if "--review" in args:
        import bx_review
        views = tuple(args.get("--views", "front,right,threequarter,low").split(","))
        modes = tuple(args.get("--modes", "silhouette,matcap").split(","))
        bx_review.review(list(obs.values()), args["--review"], views=views, modes=modes,
                         res=int(args.get("--res", 900)))
    print("RESULT", json.dumps({"objects": len(obs), "tris": tris, **dims}))


main()
