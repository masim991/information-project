"""Shared helpers for the bookshelf build (paths, node builder, bmesh mesh builder)."""
import os
import bpy
import bmesh
from mathutils import Vector

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPTS)
RENDERS = os.path.join(ROOT, "renders")
REVIEW = os.path.join(ROOT, "review")
TEXTURES = os.path.join(ROOT, "textures")
BLEND = os.path.join(ROOT, "bookshelf.blend")
GLB = os.path.join(ROOT, "bookshelf.glb")
SKILLS = r"C:\Users\magab\.claude\skills"

HEROES = [("academics", "2f5949"), ("support", "38576a"), ("life", "78472f"),
          ("videos", "394768"), ("interviews", "67394b")]


def srgb_hex_to_linear(h):
    out = []
    for i in range(3):
        c = int(h[2 * i:2 * i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def get_collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
    return col


def new_material(name):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    m.node_tree.nodes.clear()
    m.use_backface_culling = True
    return m


class NB:
    """Tiny shader-node builder: sockets or constants accepted everywhere."""

    def __init__(self, mat):
        self.nt = mat.node_tree
        self.N = self.nt.nodes
        self.L = self.nt.links

    def set(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.L.new(v, sock)
        elif v is not None:
            if hasattr(sock, "default_value"):
                dv = sock.default_value
                if hasattr(dv, "__len__") and not isinstance(v, (tuple, list)):
                    v = [v] * len(dv)
                if hasattr(dv, "__len__") and len(v) == 3 and len(dv) == 4:
                    v = tuple(v) + (1.0,)
                sock.default_value = v

    def node(self, typ, ins=None, **props):
        n = self.N.new(typ)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (ins or {}).items():
            self.set(n.inputs[k], v)
        return n

    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.N.new("ShaderNodeMath")
        n.operation = op
        n.use_clamp = clamp
        self.set(n.inputs[0], a)
        if b is not None:
            self.set(n.inputs[1], b)
        if c is not None:
            self.set(n.inputs[2], c)
        return n.outputs[0]

    def add(self, a, b): return self.math("ADD", a, b)
    def sub(self, a, b): return self.math("SUBTRACT", a, b)
    def mul(self, a, b): return self.math("MULTIPLY", a, b)
    def gt(self, a, b): return self.math("GREATER_THAN", a, b)
    def lt(self, a, b): return self.math("LESS_THAN", a, b)
    def frac(self, a): return self.math("FRACT", a)
    def floor(self, a): return self.math("FLOOR", a)

    def band(self, x, lo, hi):
        return self.mul(self.gt(x, lo), self.lt(x, hi))

    def rect(self, u, v, u0, u1, v0, v1):
        return self.mul(self.band(u, u0, u1), self.band(v, v0, v1))

    def smooth(self, x, lo, hi):
        n = self.N.new("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        self.set(n.inputs["Value"], x)
        n.inputs["From Min"].default_value = lo
        n.inputs["From Max"].default_value = hi
        return n.outputs["Result"]

    def mixc(self, fac, a, b, blend="MIX"):
        n = self.N.new("ShaderNodeMix")
        n.data_type = "RGBA"
        n.blend_type = blend
        self.set(n.inputs[0], fac)
        self.set(n.inputs[6], a)
        self.set(n.inputs[7], b)
        return n.outputs[2]

    def mixf(self, fac, a, b):
        n = self.N.new("ShaderNodeMix")
        n.data_type = "FLOAT"
        self.set(n.inputs[0], fac)
        self.set(n.inputs[2], a)
        self.set(n.inputs[3], b)
        return n.outputs[0]

    def ramp(self, fac, stops, interp="LINEAR"):
        n = self.N.new("ShaderNodeValToRGB")
        cr = n.color_ramp
        cr.interpolation = interp
        els = cr.elements
        while len(els) > 1:
            els.remove(els[-1])
        p0, c0 = stops[0]
        els[0].position = p0
        els[0].color = tuple(c0) + (1.0,) if len(c0) == 3 else c0
        for p, c in stops[1:]:
            e = els.new(p)
            e.color = tuple(c) + (1.0,) if len(c) == 3 else c
        self.set(n.inputs[0], fac)
        return n.outputs[0]

    def noise(self, vec, scale=1.0, detail=2.0, rough=0.5, dist=0.0, dims="3D"):
        n = self.N.new("ShaderNodeTexNoise")
        n.noise_dimensions = dims
        self.set(n.inputs["Vector"], vec)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        n.inputs["Distortion"].default_value = dist
        return n

    def white(self, vec):
        n = self.N.new("ShaderNodeTexWhiteNoise")
        n.noise_dimensions = "3D"
        self.set(n.inputs["Vector"], vec)
        return n

    def xyz(self, x, y, z=0.0):
        n = self.N.new("ShaderNodeCombineXYZ")
        self.set(n.inputs[0], x)
        self.set(n.inputs[1], y)
        self.set(n.inputs[2], z)
        return n.outputs[0]

    def sep(self, vec):
        n = self.N.new("ShaderNodeSeparateXYZ")
        self.set(n.inputs[0], vec)
        return n.outputs[0], n.outputs[1], n.outputs[2]

    def sepc(self, col):
        n = self.N.new("ShaderNodeSeparateColor")
        self.set(n.inputs[0], col)
        return n.outputs[0], n.outputs[1], n.outputs[2]

    def uv(self, name=None):
        n = self.N.new("ShaderNodeUVMap")
        if name:
            n.uv_map = name
        return n.outputs["UV"]

    def bsdf(self, color, rough, metal=0.0, height=None, bump_strength=0.3,
             bump_dist=0.001, extra=None):
        p = self.node("ShaderNodeBsdfPrincipled")
        self.set(p.inputs["Base Color"], color)
        self.set(p.inputs["Roughness"], rough)
        self.set(p.inputs["Metallic"], metal)
        for k, v in (extra or {}).items():
            self.set(p.inputs[k], v)
        if height is not None:
            b = self.node("ShaderNodeBump")
            b.inputs["Strength"].default_value = bump_strength
            b.inputs["Distance"].default_value = bump_dist
            self.set(b.inputs["Height"], height)
            self.L.new(b.outputs["Normal"], p.inputs["Normal"])
        out = self.node("ShaderNodeOutputMaterial")
        self.L.new(p.outputs[0], out.inputs["Surface"])
        return p


class MeshBuilder:
    """Collect verts and faces with per-corner UVs and an int 'part' tag, then build a mesh."""

    def __init__(self):
        self.verts = []
        self.faces = []  # (indices, uvs, part, mat)

    def v(self, co):
        self.verts.append(Vector(co))
        return len(self.verts) - 1

    def f(self, idx, uvs, part=0, mat=0):
        self.faces.append((list(idx), list(uvs), part, mat))

    def to_bmesh(self):
        bm = bmesh.new()
        bv = [bm.verts.new(c) for c in self.verts]
        bm.verts.ensure_lookup_table()
        uvl = bm.loops.layers.uv.new("UVMap")
        partl = bm.faces.layers.int.new("part")
        for idx, uvs, part, mat in self.faces:
            try:
                face = bm.faces.new([bv[i] for i in idx])
            except ValueError:
                continue
            face[partl] = part
            face.material_index = mat
            for loop, uv in zip(face.loops, uvs):
                loop[uvl].uv = uv
        return bm
