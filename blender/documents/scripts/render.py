# Cycles stills. Adds render-only look-dev on top of the glTF-clean materials
# (cloth wear from the 'wear' attribute, large-scale cloth mottling, paper fibre bump)
# without saving them to documents.blend.
# blender -b documents.blend -P render.py -- <pct> <samples> <shot,shot,...> [outdir]
import bpy, os, sys

argv = sys.argv[sys.argv.index("--") + 1:]
pct, samples = int(argv[0]), int(argv[1])
shots = argv[2].split(",")
ROOT = os.path.dirname(bpy.data.filepath)
outdir = os.path.join(ROOT, argv[3]) if len(argv) > 3 else os.path.join(ROOT, "renders")
os.makedirs(outdir, exist_ok=True)
sc = bpy.context.scene
SHOTS = {"closed": ("cam_closed", 0), "half_open": ("cam_half", 17),
         "open_topdown": ("cam_top", 36), "detail_macro": ("cam_macro", 36)}


def lookdev_cloth(m):
    nt = m.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]; tex = N["BASE"]
    att = N.new("ShaderNodeAttribute"); att.attribute_name = "wear"; att.attribute_type = "GEOMETRY"
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 900
    tc = N.new("ShaderNodeTexCoord")
    Lk.new(tc.outputs["Object"], noise.inputs["Vector"])
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    Lk.new(att.outputs["Fac"], mul.inputs[0]); Lk.new(noise.outputs["Fac"], mul.inputs[1])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[1].position = 0.75
    Lk.new(mul.outputs[0], ramp.inputs[0])
    worn = N.new("ShaderNodeMix"); worn.data_type = "RGBA"; worn.blend_type = "SCREEN"
    worn.inputs[0].default_value = 0.3
    Lk.new(tex.outputs[0], worn.inputs[6]); worn.inputs[7].default_value = (0.55, 0.6, 0.52, 1)
    mott = N.new("ShaderNodeTexNoise"); mott.inputs["Scale"].default_value = 18; mott.inputs["Detail"].default_value = 3
    Lk.new(tc.outputs["Object"], mott.inputs["Vector"])
    mm = N.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"
    mm.inputs[0].default_value = 0.12
    Lk.new(tex.outputs[0], mm.inputs[6]); Lk.new(mott.outputs["Color"], mm.inputs[7])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    Lk.new(ramp.outputs[0], mix.inputs[0]); Lk.new(mm.outputs[2], mix.inputs[6]); Lk.new(worn.outputs[2], mix.inputs[7])
    Lk.new(mix.outputs[2], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.8; rr.inputs[4].default_value = 0.95
    Lk.new(ramp.outputs[0], rr.inputs[0]); Lk.new(rr.outputs[0], b.inputs["Roughness"])


def lookdev_paper(m, strength=0.04):
    nt = m.node_tree; N, Lk = nt.nodes, nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2500; nz.inputs["Detail"].default_value = 6
    Lk.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = 0.0001
    Lk.new(nz.outputs["Fac"], bump.inputs["Height"])
    if b.inputs["Normal"].is_linked:
        Lk.new(b.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    Lk.new(bump.outputs[0], b.inputs["Normal"])
    b.inputs["Subsurface Weight"].default_value = 0.08
    b.inputs["Subsurface Radius"].default_value = (0.4, 0.4, 0.4)
    b.inputs["Subsurface Scale"].default_value = 0.0005


lookdev_cloth(bpy.data.materials["cloth_green"])
for n in ("paper_letter", "paper_formA", "paper_formB", "endpaper", "label_paper", "boarding_pass"):
    lookdev_paper(bpy.data.materials[n])

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.render.resolution_percentage = pct
sc.render.image_settings.file_format = "PNG"
for s in shots:
    cam, fr = SHOTS[s]
    sc.camera = bpy.data.objects[cam]
    sc.frame_set(fr)
    sc.render.filepath = os.path.join(outdir, s + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)
