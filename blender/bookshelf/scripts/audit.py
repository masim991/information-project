"""Run bx_audit on the final meshes. blender -b bookshelf.blend -P audit.py -- [json_out]"""
import os, sys, json
import bpy
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bs_common as C
sys.path.append(os.path.join(C.SKILLS, "blender-expert", "scripts"))
import bx_audit
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
names = ["bookshelf_case", "label_holder.00", "book_support", "book_support_cover", "book_support_leaf1"]
seen = set()
for o in bpy.data.collections["FillerBooks"].objects:
    if o.data.name not in seen and len(seen) < 3:
        seen.add(o.data.name); names.append(o.name)
res = {}
keys = ("faces", "tris", "quads_pct", "ngons", "non_manifold_edges", "loose_verts", "loose_edges",
        "zero_area_faces", "duplicate_verts", "flipped_faces", "self_intersections", "boundary_loops")
for n in names:
    r = bx_audit.audit(bpy.data.objects[n])
    res[n] = {k: (len(r[k]) if isinstance(r.get(k), list) else r.get(k)) for k in keys if k in r}
    res[n]["problems"] = bx_audit.verdict(r, deforming=False)
    print("AUDIT", n, json.dumps(res[n]))
if argv:
    json.dump(res, open(argv[0], "w"), indent=1)
