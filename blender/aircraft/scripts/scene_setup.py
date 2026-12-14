"""Render environment in aircraft.blend: runway with ICAO-style markings, grass field,
sun + physical sky (single scattering = the former Nishita model), mist haze, compositor.
Everything lives in collection "Environment"; the glb export ignores it.

blender -b aircraft.blend --factory-startup --python-exit-code 1 -P scene_setup.py
"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.append(r"C:\Users\magab\.claude\skills\blender-lighting-rendering\scripts")
import bx_light as BL  # noqa: E402

ENV = "Environment"
Y_TH = -1100.0          # runway threshold (approach end) station
RWY_LEN = 3200.0


def coll():
    c = bpy.data.collections.get(ENV)
    if c is None:
        c = bpy.data.collections.new(ENV)
        bpy.context.scene.collection.children.link(c)
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return c


def plane(name, x0, x1, y0, y1, z, nx=1, ny=1):
    me = bpy.data.meshes.new(name)
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            verts.append((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, z))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    bpy.data.collections[ENV].objects.link(ob)
    return ob


class NB:
    """tiny node-building helper for shader math"""

    def __init__(self, nt):
        self.nt = nt

    def node(self, kind, **kw):
        n = self.nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def math(self, op, a, b=None, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                self.nt.links.new(x, n.inputs[i])
        return n.outputs[0]

    def band(self, v, lo, hi):
        return self.math("MULTIPLY", self.math("GREATER_THAN", v, lo), self.math("LESS_THAN", v, hi))

    def mul(self, *xs):
        out = xs[0]
        for x in xs[1:]:
            out = self.math("MULTIPLY", out, x)
        return out

    def add(self, *xs):
        out = xs[0]
        for x in xs[1:]:
            out = self.math("ADD", out, x)
        return out

    def mixc(self, fac, a, b):
        m = self.node("ShaderNodeMix", data_type="RGBA")
        self.nt.links.new(fac, m.inputs["Factor"])
        for sock, val in ((6, a), (7, b)):
            if isinstance(val, tuple):
                m.inputs[sock].default_value = (*val, 1)
            else:
                self.nt.links.new(val, m.inputs[sock])
        return m.outputs[2]


def runway_material():
    mat = bpy.data.materials.get("M_Runway") or bpy.data.materials.new("M_Runway")
    nt = mat.node_tree
    nt.nodes.clear()
    B = NB(nt)
    out = B.node("ShaderNodeOutputMaterial")
    bsdf = B.node("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    tc = B.node("ShaderNodeTexCoord")
    sep = B.node("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    X = B.math("ABSOLUTE", sep.outputs[0])
    Y = sep.outputs[1]
    Yr = B.math("SUBTRACT", Y, Y_TH)          # metres past the threshold
    # markings
    edge = B.band(X, 21.6, 22.5)
    cl = B.mul(B.math("LESS_THAN", X, 0.45),
               B.math("LESS_THAN", B.math("FLOORED_MODULO", Yr, 50.0), 30.0),
               B.math("GREATER_THAN", Yr, 60.0))
    bar = B.mul(B.band(Yr, 0.0, 3.0), B.math("LESS_THAN", X, 22.5))
    piano = B.mul(B.band(Yr, 6.0, 51.0), B.band(X, 3.0, 20.5),
                  B.math("LESS_THAN", B.math("FLOORED_MODULO", B.math("SUBTRACT", X, 3.0), 3.6), 1.8))
    aim = B.mul(B.band(X, 9.0, 15.0), B.band(Yr, 400.0, 450.0))
    tdz = None
    for y0 in (150.0, 300.0, 550.0, 700.0):
        t = B.mul(B.band(Yr, y0, y0 + 22.5), B.band(X, 9.0, 15.5),
                  B.math("LESS_THAN", B.math("FLOORED_MODULO", B.math("SUBTRACT", X, 9.0), 2.3), 1.5))
        tdz = t if tdz is None else B.add(tdz, t)
    marks = B.math("MINIMUM", B.add(edge, cl, bar, piano, aim, tdz), 1.0)
    # wear on the paint
    nz = B.node("ShaderNodeTexNoise", noise_dimensions="3D")
    nz.inputs["Scale"].default_value = 0.9
    nz.inputs["Detail"].default_value = 5
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    wear = B.math("GREATER_THAN", nz.outputs["Fac"], 0.36)
    marks = B.mul(marks, B.math("ADD", B.mul(wear, 0.55), 0.45))
    # asphalt: grain + patches + rubber deposits in the touchdown zone
    vec_s = B.node("ShaderNodeMapping")
    vec_s.inputs["Scale"].default_value = (1.0, 0.06, 1.0)
    nt.links.new(tc.outputs["Object"], vec_s.inputs["Vector"])
    rub = B.node("ShaderNodeTexNoise")
    rub.inputs["Scale"].default_value = 0.8
    rub.inputs["Detail"].default_value = 4
    nt.links.new(vec_s.outputs[0], rub.inputs["Vector"])
    rubber = B.mul(B.math("LESS_THAN", X, 7.5), B.band(Yr, 200.0, 1100.0),
                   B.math("SUBTRACT", 1.0, B.math("DIVIDE", X, 7.5)),
                   B.math("MULTIPLY", rub.outputs["Fac"], 1.2))
    grain = B.node("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 40.0
    grain.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], grain.inputs["Vector"])
    patch = B.node("ShaderNodeTexNoise")
    patch.inputs["Scale"].default_value = 0.05
    patch.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], patch.inputs["Vector"])
    shoulder = B.math("GREATER_THAN", X, 22.5)
    base = B.mixc(patch.outputs["Fac"], (0.035, 0.035, 0.037), (0.065, 0.063, 0.06))
    base = B.mixc(B.math("MULTIPLY", grain.outputs["Fac"], 0.5), base, (0.085, 0.082, 0.078))
    base = B.mixc(B.math("MULTIPLY", shoulder, 0.6), base, (0.13, 0.125, 0.115))
    base = B.mixc(B.math("MINIMUM", rubber, 0.85), base, (0.018, 0.018, 0.02))
    col = B.mixc(marks, base, (0.62, 0.62, 0.6))
    nt.links.new(col, bsdf.inputs["Base Color"])
    rough = B.math("ADD", B.mul(marks, -0.2), 0.82)
    nt.links.new(rough, bsdf.inputs["Roughness"])
    bump = B.node("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.003
    bump.inputs["Strength"].default_value = 0.35
    nt.links.new(grain.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return mat


def grass_material():
    mat = bpy.data.materials.get("M_Grass") or bpy.data.materials.new("M_Grass")
    nt = mat.node_tree
    nt.nodes.clear()
    B = NB(nt)
    out = B.node("ShaderNodeOutputMaterial")
    bsdf = B.node("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    tc = B.node("ShaderNodeTexCoord")
    n1 = B.node("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.02
    n1.inputs["Detail"].default_value = 5
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    n2 = B.node("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 3.0
    n2.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    # field-scale patches (Voronoi cells ~150 m) + mid noise, contrast-ramped
    vor = B.node("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 0.0065
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    cell = B.math("MULTIPLY", B.math("ADD", vor.outputs["Distance"], 0.0), 1.0)
    pick = vor.outputs["Color"]
    sepc = B.node("ShaderNodeSeparateColor")
    nt.links.new(pick, sepc.inputs[0])
    m1 = B.math("ADD", B.mul(sepc.outputs[0], 0.7), B.mul(n1.outputs["Fac"], 0.6))
    m1 = B.math("SUBTRACT", m1, 0.35, clamp=True)
    c = B.mixc(m1, (0.035, 0.055, 0.016), (0.16, 0.13, 0.05))
    c = B.mixc(B.mul(sepc.outputs[1], 0.35), c, (0.06, 0.075, 0.03))
    c = B.mixc(B.math("MULTIPLY", n2.outputs["Fac"], 0.4), c, (0.09, 0.085, 0.035))
    nt.links.new(c, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    bump = B.node("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.02
    bump.inputs["Strength"].default_value = 0.6
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return mat


def main():
    sc = bpy.context.scene
    coll()
    rw = plane("runway", -30.0, 30.0, Y_TH - 60.0, Y_TH + RWY_LEN, 0.0, 6, 64)
    rw.data.materials.append(runway_material())
    gr = plane("ground", -12000.0, 12000.0, -12000.0, 12000.0, -0.03, 1, 1)
    gr.data.materials.append(grass_material())
    # world: physical sky with aerosols for a soft golden-hour sky
    w = sc.world or bpy.data.worlds.new("World")
    sc.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.name = "Background"
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.name = "BX_Sky"
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_size = math.radians(0.55)
    sky.air_density = 1.0
    sky.aerosol_density = 2.5
    sky.ozone_density = 1.0
    nt.links.new(sky.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.35
    w.mist_settings.start = 40.0
    w.mist_settings.depth = 4500.0
    w.mist_settings.falloff = "QUADRATIC"
    # sun lamp (direction set per shot)
    sun_data = bpy.data.lights.get("Sun") or bpy.data.lights.new("Sun", "SUN")
    sun = bpy.data.objects.new("Sun", sun_data)
    bpy.data.collections[ENV].objects.link(sun)
    sun_data.angle = math.radians(0.8)
    sun_data.color = (1.0, 0.88, 0.74)
    sun_data.energy = 5.0
    # camera
    cam_data = bpy.data.cameras.get("Cam") or bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.data.collections[ENV].objects.link(cam)
    sc.camera = cam
    cam_data.clip_start, cam_data.clip_end = 0.2, 30000
    # render
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    sc.view_layers[0].use_pass_mist = True
    BL.preset_cycles(sc, quality="preview", budget="film")
    sc.cycles.samples = 128
    sc.cycles.max_bounces = 6
    sc.cycles.glossy_bounces = 4
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.95
    # compositor: mist haze tinted with the low-sun sky colour, light bloom + vignette
    tree, rl, gout = BL.comp_tree(sc, name="AC_Comp", reset=True)
    haze = tree.nodes.new("ShaderNodeMix")
    haze.data_type = "RGBA"
    haze.name = "Haze"
    haze.inputs[7].default_value = (0.95, 0.72, 0.52, 1.0)
    pw = tree.nodes.new("ShaderNodeMath")
    pw.operation = "MULTIPLY"
    pw.inputs[1].default_value = 0.30
    pw.name = "HazeAmount"
    tree.links.new(rl.outputs["Mist"], pw.inputs[0])
    tree.links.new(pw.outputs[0], haze.inputs["Factor"])
    tree.links.new(rl.outputs["Image"], haze.inputs[6])
    BL.comp_finish(sc, bloom=0.12, threshold=1.2, vignette=0.18, contrast=0.04,
                   source=haze.outputs[2])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "aircraft.blend"))
    print("RESULT env ok")


main()
