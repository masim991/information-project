"""Paint the texture sets and build the PBR materials on aircraft.blend (in place).

blender -b aircraft.blend --factory-startup --python-exit-code 1 -P texture.py -- [--res 2048]
All materials are a single Principled BSDF fed by image textures or constants, so the
glTF exporter maps them 1:1 (baseColor, metallicRoughness, normal, clearcoat).
"""
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.append(HERE)
import ac_textures as TX  # noqa: E402

TEX_DIR = os.path.join(ROOT, "textures")


def reset(mat):
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (400, 0)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.location = (100, 0)
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    return nt, b


def coat(b, on):
    if on:
        b.inputs["Coat Weight"].default_value = 1.0
        b.inputs["Coat Roughness"].default_value = 0.04
        b.inputs["Coat IOR"].default_value = 1.5


def textured(mat, imgs, use_coat, nrm_strength=1.0):
    nt, b = reset(mat)
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    uv.location = (-900, 0)
    nodes = {}
    for i, kind in enumerate(("color", "mr", "nrm")):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = imgs[kind]
        t.location = (-650, 300 - 300 * i)
        t.interpolation = "Linear"
        nt.links.new(uv.outputs["UV"], t.inputs["Vector"])
        nodes[kind] = t
    nt.links.new(nodes["color"].outputs["Color"], b.inputs["Base Color"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    sep.location = (-300, 0)
    nt.links.new(nodes["mr"].outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], b.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], b.inputs["Metallic"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.location = (-300, -300)
    nm.uv_map = "UVMap"
    nm.inputs["Strength"].default_value = nrm_strength
    nt.links.new(nodes["nrm"].outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    coat(b, use_coat)
    mat.diffuse_color = (0.8, 0.8, 0.8, 1)


def const(name, rgb, rough, metal=0.0, use_coat=False, emit=None, emit_strength=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt, b = reset(mat)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    coat(b, use_coat)
    mat.diffuse_color = (*rgb, 1)
    return mat


def srgb2lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args = dict(zip(argv[::2], argv[1::2]))
    res = int(args.get("--res", 2048))
    os.makedirs(TEX_DIR, exist_ok=True)
    t0 = time.time()
    sets = {}
    for key, fn in (("fuselage", lambda: TX.fuselage(res)), ("wing", lambda: TX.wing(res)),
                    ("tail", lambda: TX.tail(res)),
                    ("nacelle", lambda: TX.nacelle(res // 2, res))):
        T = fn()
        sets[key] = TX.save_set(T, TEX_DIR, strength=(3.0, 3.0))
        print("painted", key, round(time.time() - t0, 1), "s")
    textured(bpy.data.materials["M_Fuselage"], sets["fuselage"], True)
    textured(bpy.data.materials["M_Wing"], sets["wing"], False)
    textured(bpy.data.materials["M_Tail"], sets["tail"], True)
    textured(bpy.data.materials["M_Nacelle"], sets["nacelle"], True)
    L = srgb2lin
    const("M_PaintWhite", L(TX.WHITE), 0.22, use_coat=True)
    const("M_PaintBelly", L(TX.BELLY), 0.28, use_coat=True)
    const("M_Fan", L((0.55, 0.56, 0.58)), 0.32, 1.0)
    const("M_Gear", L((0.70, 0.71, 0.72)), 0.45, 0.0)
    const("M_Chrome", L((0.92, 0.92, 0.93)), 0.08, 1.0)
    const("M_DarkMetal", L((0.16, 0.16, 0.17)), 0.5, 1.0)
    const("M_Lens", L((0.85, 0.86, 0.88)), 0.05, 0.0, emit=(1, 0.95, 0.85), emit_strength=0.3)
    const("M_Tire", L((0.07, 0.07, 0.075)), 0.82, 0.0)
    const("M_Rim", L((0.62, 0.63, 0.65)), 0.35, 1.0)
    const("M_Antenna", L((0.25, 0.26, 0.27)), 0.45, 0.0)
    const("M_LightRed", L((0.6, 0.05, 0.03)), 0.2, 0.0, emit=(1, 0.05, 0.02), emit_strength=6.0)
    const("M_LightGreen", L((0.05, 0.6, 0.15)), 0.2, 0.0, emit=(0.05, 1, 0.2), emit_strength=6.0)
    const("M_Well", L((0.06, 0.06, 0.065)), 0.8, 0.0)
    # APU exhaust: matte soot, so the pipe does not read as a glowing nozzle against the sun
    soot = const("M_Soot", L((0.025, 0.024, 0.023)), 0.9, 0.0)
    bpy.data.objects["apu_exhaust"].data.materials[0] = soot
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "aircraft.blend"))
    print("RESULT textures", res, round(time.time() - t0, 1), "s")


main()
