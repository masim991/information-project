# bx_audit on the final asset meshes -> review/audit.json + one summary line per mesh.
import bpy, os, sys, json
sys.path.append("C:/Users/magab/.claude/skills/blender-expert/scripts")
import bx_audit

ROOT = os.path.dirname(bpy.data.filepath)
res = {}
for ob in bpy.data.collections["asset"].objects:
    if ob.type != "MESH":
        continue
    r = bx_audit.audit(ob)
    deforming = ob.name == "folder_cover"
    r["problems"] = bx_audit.verdict(r, deforming=deforming)
    res[ob.name] = r
    keys = ("faces", "tris", "quads_pct", "ngons", "non_manifold_edges", "loose_verts", "duplicate_verts",
            "flipped_faces", "self_intersections", "zero_area_faces")
    print("AUDIT", ob.name, {k: r.get(k) for k in keys if k in r}, "PROBLEMS", r["problems"])
os.makedirs(os.path.join(ROOT, "review"), exist_ok=True)
with open(os.path.join(ROOT, "review", "audit.json"), "w") as f:
    json.dump(res, f, indent=1, default=str)
print("AUDIT_DONE")
