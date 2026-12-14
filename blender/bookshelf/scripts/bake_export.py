"""Bake procedural materials to textures, swap to plain Principled materials and export
bookshelf.glb. Does not save the .blend (the saved file keeps the procedural look-dev).
blender -b bookshelf.blend --factory-startup --python-exit-code 1 -P bake_export.py"""
import os
import sys

import bpy
import bmesh
import numpy as np

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bs_common as C
from bs_common import NB

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.render.bake.margin = 6
sc.render.bake.use_clear = True
TX = C.TEXTURES
os.makedirs(TX, exist_ok=True)


def new_image(name, size, data=False):
    img = bpy.data.images.get(name)
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new(name, size, size, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color" if data else "sRGB"
    return img


def principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def output(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL")


def src(sock):
    return sock.links[0].from_socket if sock.is_linked else sock.default_value


def set_target(mats, img):
    for m in mats:
        nt = m.node_tree
        n = nt.nodes.get("BAKE_TARGET") or nt.nodes.new("ShaderNodeTexImage")
        n.name = "BAKE_TARGET"
        n.image = img
        nt.nodes.active = n


def wire_emit(mats, what):
    """Route base colour or an ORM packing into an Emission shader for an EMIT bake."""
    for m in mats:
        nb = NB(m)
        p, out = principled(m), output(m)
        em = nb.node("ShaderNodeEmission")
        em.name = "BAKE_EMIT"
        if what == "color":
            nb.set(em.inputs["Color"], src(p.inputs["Base Color"]))
        else:
            cc = nb.node("ShaderNodeCombineColor")
            cc.inputs[0].default_value = 1.0
            nb.set(cc.inputs[1], src(p.inputs["Roughness"]))
            nb.set(cc.inputs[2], src(p.inputs["Metallic"]))
            nb.L.new(cc.outputs[0], em.inputs["Color"])
        nb.L.new(em.outputs[0], out.inputs["Surface"])


def unwire_emit(mats):
    for m in mats:
        nt = m.node_tree
        p, out = principled(m), output(m)
        nt.links.new(p.outputs[0], out.inputs["Surface"])


def bake(obj, btype, samples):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    sc.cycles.samples = samples
    kw = {"type": btype}
    if btype == "NORMAL":
        kw["normal_space"] = "TANGENT"
    bpy.ops.object.bake(**kw)


def save(img, name, fmt, quality=88):
    path = os.path.join(TX, name)
    img.filepath_raw = path
    img.file_format = fmt
    if fmt == "JPEG":
        img.save(filepath=path, quality=quality)
    else:
        img.save(filepath=path)
    img.filepath = path
    return path


def atlas_plane(name, mat, sx, sy):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new((x * sx, y * sy, 0)) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]
    f = bm.faces.new(vs)
    for l, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uvl].uv = uv
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


def bake_atlas(prefix, mat, sx, sy, size_c=2048, size_d=1024):
    ob = atlas_plane(prefix + "_plane", mat, sx, sy)
    res = {}
    for kind, size, data, btype, spp in (("color", size_c, False, "EMIT", 8),
                                         ("orm", size_d, True, "EMIT", 8),
                                         ("normal", size_d, True, "NORMAL", 8)):
        img = new_image(f"{prefix}_{kind}", size, data)
        set_target([mat], img)
        if btype == "EMIT":
            wire_emit([mat], kind)
        bake(ob, btype, spp)
        unwire_emit([mat])
        res[kind] = img
    bpy.data.objects.remove(ob)
    return res


def baked_material(name, imgs, rough=None, double=False):
    m = C.new_material(name)
    m.use_backface_culling = not double
    nb = NB(m)
    uv = nb.uv("UVMap")
    tc = nb.node("ShaderNodeTexImage", image=imgs["color"])
    nb.L.new(uv, tc.inputs[0])
    p = nb.bsdf(tc.outputs["Color"], rough if rough is not None else 0.5, 0.0)
    if "orm" in imgs:
        to = nb.node("ShaderNodeTexImage", image=imgs["orm"])
        nb.L.new(uv, to.inputs[0])
        sp = nb.node("ShaderNodeSeparateColor")
        nb.L.new(to.outputs["Color"], sp.inputs[0])
        nb.L.new(sp.outputs[1], p.inputs["Roughness"])
        nb.L.new(sp.outputs[2], p.inputs["Metallic"])
    tn = nb.node("ShaderNodeTexImage", image=imgs["normal"])
    nb.L.new(uv, tn.inputs[0])
    nm = nb.node("ShaderNodeNormalMap")
    nb.L.new(tn.outputs["Color"], nm.inputs["Color"])
    nb.L.new(nm.outputs["Normal"], p.inputs["Normal"])
    return m


def main():
    case = bpy.data.objects["bookshelf_case"]
    oak = [bpy.data.materials["oak_veneer"], bpy.data.materials["oak_edge"]]
    # ---------------- shelf: colour, AO, normal on the packed unique UVs
    sc.world.light_settings.distance = 0.25
    col = new_image("shelf_color", 2048)
    set_target(oak, col)
    wire_emit(oak, "color")
    bake(case, "EMIT", 4)
    unwire_emit(oak)
    ao = new_image("shelf_ao", 2048, True)
    set_target(oak, ao)
    bake(case, "AO", 48)
    nrm = new_image("shelf_normal", 1024, True)
    set_target(oak, nrm)
    bake(case, "NORMAL", 4)
    c = np.empty(len(col.pixels), dtype=np.float32)
    col.pixels.foreach_get(c)
    a = np.empty(len(ao.pixels), dtype=np.float32)
    ao.pixels.foreach_get(a)
    c, a = c.reshape(-1, 4), a.reshape(-1, 4)[:, :1]
    c[:, :3] *= (0.30 + 0.70 * np.clip(a, 0, 1)) ** 0.75
    col.pixels.foreach_set(c.ravel())
    col.update()
    save(col, "shelf_color.jpg", "JPEG")
    save(ao, "shelf_ao_debug.png", "PNG")
    save(nrm, "shelf_normal.png", "PNG")
    # ---------------- book atlases (procedural evaluated in UV space)
    fill = bake_atlas("books", bpy.data.materials["books_cloth"], 3.6, 1.3)
    hero = bake_atlas("hero", bpy.data.materials["hero_cloth"], 2.75, 0.5)
    for pre, d in (("books", fill), ("hero", hero)):
        save(d["color"], f"{pre}_color.jpg", "JPEG")
        save(d["orm"], f"{pre}_orm.jpg", "JPEG", 92)
        save(d["normal"], f"{pre}_normal.png", "PNG")
    os.remove(os.path.join(TX, "shelf_ao_debug.png"))

    # ---------------- swap to baked Principled materials
    m_shelf = baked_material("shelf_oak", {"color": col, "normal": nrm}, rough=0.42)
    m_books = baked_material("books", fill)
    m_hero = baked_material("hero_books", hero)
    m_leaf = baked_material("hero_pages", hero, double=True)
    m_brass = C.new_material("brass_plain")
    NB(m_brass).bsdf((0.78, 0.56, 0.28), 0.3, 1.0)
    m_card = C.new_material("label_card_plain")
    NB(m_card).bsdf((0.80, 0.77, 0.68), 0.7, 0.0)
    swap = {"oak_veneer": m_shelf, "oak_edge": m_shelf, "books_cloth": m_books,
            "hero_cloth": m_hero, "hero_leaf": m_leaf, "brass": m_brass, "label_card": m_card}
    me = case.data
    for p in me.polygons:
        p.material_index = 0
    me.materials.pop(index=1)
    if "grain" in me.uv_layers:
        me.uv_layers.remove(me.uv_layers["grain"])
    objs = [o for cn in ("Shelf", "FillerBooks", "HeroBooks") for o in bpy.data.collections[cn].objects]
    for mesh in {o.data for o in objs}:
        for i, m in enumerate(mesh.materials):
            if m and m.name in swap:
                mesh.materials[i] = swap[m.name]
    # ---------------- animation: every hero gets its own clip (same rig)
    for h, _ in C.HEROES:
        act = bpy.data.actions[f"pull_{h}"]
        names = [f"book_{h}", f"book_{h}_cover"] + [f"book_{h}_leaf{i}" for i in (1, 2, 3)]
        for n in names:
            o = bpy.data.objects[n]
            ad = o.animation_data_create()
            ad.action = act
            ad.action_slot = act.slots[next(i for i, s in enumerate(act.slots) if s.name_display == n)]
    sc.frame_set(1)
    for o in bpy.context.view_layer.objects:
        o.select_set(o in objs)
    bpy.ops.export_scene.gltf(
        filepath=C.GLB, export_format="GLB", use_selection=True, export_yup=True,
        export_apply=False, export_texcoords=True, export_normals=True, export_tangents=False,
        export_materials="EXPORT", export_image_format="AUTO", export_animations=True,
        export_animation_mode="ACTIONS", export_anim_slide_to_zero=True,
        export_force_sampling=True, export_frame_range=False, export_extras=False,
        export_cameras=False, export_lights=False)
    print("EXPORTED", C.GLB, os.path.getsize(C.GLB))


if __name__ == "__main__":
    main()
