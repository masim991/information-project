# Side-profile strip of the opening (frames 0..36) plus the final review sheet.
import bpy, os, sys
sys.path.append("C:/Users/magab/.claude/skills/blender-expert/scripts")
import bx_review

ROOT = os.path.dirname(bpy.data.filepath)
sc = bpy.context.scene
objs = [bpy.data.objects[n] for n in ("folder_case", "folder_cover", "paper_block", "sheet_3_letter", "passport")]
paths, labels = [], []
for f in (0, 6, 12, 18, 24, 30, 36):
    sc.frame_set(f)
    out = os.path.join(ROOT, "review", "anim", f"f{f:02d}")
    # fixed framing: focus sphere covering the full swing, seen from the head end (-Y)
    bx_review.review(objs, out, views=("front",), modes=("matcap",), res=420,
                     focus=((-0.11, 0.0, 0.11), 0.24))
    paths.append(os.path.join(out, "matcap_front.png"))
    labels.append(f"frame {f}")
print("STRIP", bx_review._tile(paths, 1, len(paths), os.path.join(ROOT, "review", "anim_strip.png"), labels))
# hinge close-ups through the swing
paths = []
for f in (0, 9, 18, 27, 36):
    sc.frame_set(f)
    out = os.path.join(ROOT, "review", "hinge", f"f{f:02d}")
    bx_review.review(objs, out, views=("front",), modes=("matcap",), res=420, focus=((-0.108, -0.15, 0.012), 0.014))
    paths.append(os.path.join(out, "matcap_front.png"))
print("HINGE", bx_review._tile(paths, 1, len(paths), os.path.join(ROOT, "review", "hinge_strip.png"), [str(f) for f in (0, 9, 18, 27, 36)]))
# final review sheet of every asset mesh at the half-open pose
sc.frame_set(18)
allm = [o for o in bpy.data.collections["asset"].objects if o.type == "MESH"]
print("FINAL", bx_review.review(allm, os.path.join(ROOT, "review", "final"),
                                views=("front", "right", "top", "threequarter"), modes=("matcap", "wire"), res=600))
