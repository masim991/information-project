# Bake desk contact AO, then export the asset collection to documents.glb (three.js).
# Does not overwrite documents.blend (export changes live only in this process).
# blender -b documents.blend --factory-startup --python-exit-code 1 -P export.py
import bpy, os, json, struct, math
import numpy as np

ROOT = os.path.dirname(bpy.data.filepath)
TEX = os.path.join(ROOT, "textures")
GLB = os.path.join(ROOT, "documents.glb")
sc = bpy.context.scene
sc.frame_set(0)

# ---------------------------------------------------------------- desk AO bake
for ob in [o for o in bpy.data.objects if o.users_collection and o.users_collection[0].name == "hall"]:
    ob.hide_render = True
desk = bpy.data.objects["desk"]
AW, AH = 1024, 585
ao = bpy.data.images.new("desk_ao", AW, AH, alpha=False, float_buffer=True)
ao.colorspace_settings.name = "Non-Color"
nt = desk.active_material.node_tree
bn = nt.nodes.new("ShaderNodeTexImage"); bn.image = ao
for n in nt.nodes:
    n.select = False
bn.select = True; nt.nodes.active = bn
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 96
sc.world.light_settings.distance = 0.06
for o in bpy.context.view_layer.objects:
    o.select_set(False)
desk.select_set(True)
bpy.context.view_layer.objects.active = desk
# AO-equivalent: diffuse irradiance from a uniform white world, lights and hall hidden
wn = sc.world.node_tree.nodes["Background"]
wn.inputs[0].default_value = (1, 1, 1, 1); wn.inputs[1].default_value = 1.0
bk = sc.render.bake
bk.use_pass_direct, bk.use_pass_indirect, bk.use_pass_color = True, False, False
bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT"}, margin=8)
a = np.array(ao.pixels[:], np.float32).reshape(AH, AW, 4)[..., 0]          # bottom-up rows
a = a / max(np.percentile(a, 99.5), 1e-6)
nt.nodes.remove(bn)
# combine with the oak colour (resample AO to 2048 x 1170, bilinear)
col_img = bpy.data.images.load(os.path.join(TEX, "desk_col.jpg"))
CW, CH = col_img.size
c = np.array(col_img.pixels[:], np.float32).reshape(CH, CW, 4)
ys = np.linspace(0, AH - 1, CH); xs = np.linspace(0, AW - 1, CW)
y0 = np.floor(ys).astype(int); x0 = np.floor(xs).astype(int)
y1 = np.minimum(y0 + 1, AH - 1); x1 = np.minimum(x0 + 1, AW - 1)
fy = (ys - y0)[:, None]; fx = (xs - x0)[None, :]
A = (a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx) * (1 - fy) + (a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx) * fy
shade = 0.30 + 0.70 * np.clip(A, 0, 1) ** 1.3                          # contact shadow strength
c[..., :3] *= shade[..., None]           # sRGB bytes scaled: approximates a darker albedo
out = bpy.data.images.new("desk_col_ao", CW, CH, alpha=False)
out.colorspace_settings.name = "Non-Color"
out.pixels.foreach_set(c.ravel())
p = os.path.join(TEX, "desk_col_ao.jpg")
out.filepath_raw = p; out.file_format = "JPEG"
out.save(filepath=p, quality=88)
aimg = bpy.data.images.new("ao_preview", AW, AH, alpha=False)
aimg.pixels.foreach_set(np.dstack([a, a, a, np.ones_like(a)]).ravel())
aimg.filepath_raw = os.path.join(TEX, "desk_ao.png"); aimg.file_format = "PNG"; aimg.save()
print("AO range", float(a.min()), float(a.max()))
baked = bpy.data.images.load(p)
baked.colorspace_settings.name = "sRGB"
nt.nodes["BASE"].image = baked

# ---------------------------------------------------------------- export
for o in bpy.context.view_layer.objects:
    o.select_set(False)
asset = [o for o in bpy.data.objects if o.users_collection and o.users_collection[0].name == "asset"]
for o in asset:
    o.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["folder_rig"]
opts = dict(filepath=GLB, export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
            export_texcoords=True, export_normals=True, export_tangents=False, export_materials="EXPORT",
            export_image_format="AUTO", export_animations=True, export_animation_mode="ACTIONS",
            export_force_sampling=True, export_frame_range=False, export_anim_slide_to_zero=True,
            export_skins=True, export_all_influences=False, export_morph=False, export_cameras=False,
            export_lights=False, export_def_bones=True, export_optimize_animation_size=False,
            export_vertex_color="NONE", export_attributes=False, export_extras=False)
valid = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
skipped = [k for k in opts if k not in valid]
opts = {k: v for k, v in opts.items() if k in valid}
print("SKIPPED_OPTS", skipped)
bpy.ops.export_scene.gltf(**opts)

# ---------------------------------------------------------------- verify the file
size = os.path.getsize(GLB)
with open(GLB, "rb") as f:
    data = f.read()
jlen = struct.unpack("<I", data[12:16])[0]
gj = json.loads(data[20:20 + jlen])
tris = 0
for m in gj["meshes"]:
    for pr in m["primitives"]:
        if pr.get("mode", 4) == 4:
            tris += gj["accessors"][pr["indices"]]["count"] // 3
imgs = []
for im in gj.get("images", []):
    bv = gj["bufferViews"][im["bufferView"]]
    imgs.append((im.get("name"), im.get("mimeType"), bv["byteLength"]))
anims = []
for an in gj.get("animations", []):
    tmin = min(gj["accessors"][s["input"]]["min"][0] for s in an["samplers"])
    tmax = max(gj["accessors"][s["input"]]["max"][0] for s in an["samplers"])
    anims.append((an["name"], round(tmin, 3), round(tmax, 3), len(an["channels"])))
print("GLB_SIZE", size)
print("GLB_TRIS", tris)
print("GLB_NODES", [n.get("name") for n in gj["nodes"]])
print("GLB_IMAGES", imgs)
print("GLB_ANIMS", anims)
print("GLB_SKINS", [(s.get("name"), len(s["joints"])) for s in gj.get("skins", [])])
print("GLB_EXT", gj.get("extensionsUsed"))
print("GLB_MATS", [m["name"] for m in gj["materials"]])

# ---------------------------------------------------------------- re-import check
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
cov = [o for o in sc.objects if o.type == "MESH" and o.name.startswith("folder_cover")][0]
arm = [o for o in sc.objects if o.type == "ARMATURE"][0]
act = arm.animation_data.action if arm.animation_data else None
print("IMPORT action", act.name if act else None, "frame_range", tuple(act.frame_range) if act else None)
for fr in (act.frame_range[0], (act.frame_range[0] + act.frame_range[1]) / 2, act.frame_range[1]):
    sc.frame_set(int(round(fr)))
    dg = bpy.context.evaluated_depsgraph_get()
    me = cov.evaluated_get(dg).to_mesh()
    co = np.array([cov.matrix_world @ v.co for v in me.vertices])
    print(f"IMPORT f{int(fr)} cover bbox min", np.round(co.min(0), 3), "max", np.round(co.max(0), 3))
    cov.evaluated_get(dg).to_mesh_clear()
d = [o for o in sc.objects if o.name == "desk"]
print("IMPORT desk", bool(d), "objects", len(sc.objects))
print("EXPORT_DONE")
