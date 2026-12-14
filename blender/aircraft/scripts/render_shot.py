"""Render one named shot from aircraft.blend (does not save the file).

blender -b aircraft.blend --factory-startup --python-exit-code 1 -P render_shot.py -- --shot hero
    [--out path.png] [--samples 128] [--pct 100]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.append(r"C:\Users\magab\.claude\skills\blender-lighting-rendering\scripts")
import bx_light as BL  # noqa: E402

# camera position, look-at target, focal length, sun direction (towards the sun),
# aircraft offset and pitch (deg, nose up +)
SHOTS = {
    "hero": dict(cam=(-16.5, 29.0, 1.2), tgt=(-0.5, 4.0, 3.4), lens=28,
                 sun=(-0.75, 0.75, 0.11), ac=(0, 0, 0), pitch=0.0,
                 file="hero_3q_front.png"),
    "side": dict(cam=(-78.0, 2.0, 3.2), tgt=(0.0, 1.5, 4.6), lens=58,
                 sun=(-0.75, 0.62, 0.15), ac=(0, 0, 0), pitch=0.0, file="side.png"),
    "rear": dict(cam=(10.0, -1546.0, 44.0), tgt=(0.0, -1493.0, 37.0), lens=40,
                 sun=(-0.55, -0.80, 0.14), ac=(0, -1500.0, 36.0), pitch=3.0,
                 file="rear_3q.png"),
}


def aim(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args = dict(zip(argv[::2], argv[1::2]))
    shot = SHOTS[args.get("--shot", "hero")]
    sc = bpy.context.scene
    BL.cycles_gpu(sc)
    sc.cycles.samples = int(args.get("--samples", 128))
    sc.render.resolution_percentage = int(args.get("--pct", 100))
    # aircraft placement (approach shot): parent the top-level parts to a temporary root
    root = bpy.data.objects.new("AC_Root", None)
    bpy.data.collections["Aircraft"].objects.link(root)
    for o in bpy.data.collections["Aircraft"].objects:
        if o.parent is None and o is not root:
            o.parent = root
    root.location = shot["ac"]
    root.rotation_euler = (math.radians(shot["pitch"]), 0, 0)
    cam = bpy.data.objects["Cam"]
    cam.location = shot["cam"]
    aim(cam, shot["tgt"])
    cam.data.lens = shot["lens"]
    sun = bpy.data.objects["Sun"]
    d = Vector(shot["sun"]).normalized()
    sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sky = sc.world.node_tree.nodes["BX_Sky"]
    sky.sun_elevation = math.asin(d.z)
    sky.sun_rotation = math.atan2(d.x, d.y)
    if "--haze" in args:
        sc.compositing_node_group.nodes["HazeAmount"].inputs[1].default_value = float(args["--haze"])
    out = args.get("--out") or os.path.join(ROOT, "renders", shot["file"])
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("RESULT", out)


main()
