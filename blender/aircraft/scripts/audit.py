"""Run bx_audit on every aircraft mesh; print a compact table and write review/audit.json."""
import json, os, sys
import bpy
sys.path.append(r"C:\Users\magab\.claude\skills\blender-expert\scripts")
import bx_audit
out = {}
for o in sorted(bpy.data.collections["Aircraft"].all_objects, key=lambda o: o.name):
    if o.type != "MESH":
        continue
    r = bx_audit.audit(o)
    v = bx_audit.verdict(r, deforming=False)
    out[o.name] = {"faces": r.get("faces"), "tris": sum(len(p.vertices) - 2 for p in o.data.polygons),
                   "boundary_loops": len(r.get("boundary_loops", [])), "problems": v}
    print(f"{o.name:24s} tris={out[o.name]['tris']:6d} boundary={out[o.name]['boundary_loops']:3d} {v}")
path = os.path.join(os.path.dirname(bpy.data.filepath), "review", "audit.json")
json.dump(out, open(path, "w"), indent=1)
print("TOTAL_TRIS", sum(v["tris"] for v in out.values()))
