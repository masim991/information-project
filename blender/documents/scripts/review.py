# Review sheets (bx_review, Workbench) of the asset at a frame.
# blender -b documents.blend -P review.py -- <tag> <frame> [objects,comma] [focus x,y,z,r] [modes] [views]
import bpy, os, sys
sys.path.append("C:/Users/magab/.claude/skills/blender-expert/scripts")
import bx_review

argv = sys.argv[sys.argv.index("--") + 1:]
tag, frame = argv[0], int(argv[1])
names = argv[2].split(",") if len(argv) > 2 and argv[2] != "-" else None
focus = None
if len(argv) > 3 and argv[3] != "-":
    f = [float(v) for v in argv[3].split(",")]
    focus = (tuple(f[:3]), f[3])
modes = tuple(argv[4].split(",")) if len(argv) > 4 else ("matcap", "wire")
views = tuple(argv[5].split(",")) if len(argv) > 5 else ("front", "right", "top", "threequarter")
bpy.context.scene.frame_set(frame)
col = bpy.data.collections["asset"]
objs = [o for o in col.objects if o.type == "MESH" and (names is None or o.name in names)]
out = os.path.join(os.path.dirname(bpy.data.filepath), "review", tag)
print("SHEET", bx_review.review(objs, out, views=views, modes=modes, res=600, focus=focus))
