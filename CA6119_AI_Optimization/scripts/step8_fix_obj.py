"""Re-export course OBJ/MTL from the final BLEND with baked transforms and fixed MTL name."""

from __future__ import annotations

import json
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(r"D:\CA6119\CA6119_AI_Optimization")
FINAL = ROOT / "06_final_model"
BLEND = FINAL / "SnowGlobe_AI_Final.blend"
OBJ = FINAL / "SnowGlobe_AI_Final.obj"
MTL = FINAL / "SnowGlobe_AI_Final.mtl"
TEX = FINAL / "textures"
VERIFY = FINAL / "reimport_check.json"


def log(m):
    print(f"[step8-obj] {m}", flush=True)


def bbox(objs):
    coords = []
    for o in objs:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            coords.append(o.matrix_world @ Vector(c))
    mn = Vector((min(v.x for v in coords), min(v.y for v in coords), min(v.z for v in coords)))
    mx = Vector((max(v.x for v in coords), max(v.y for v in coords), max(v.z for v in coords)))
    return mn, mx, mx - mn


bpy.ops.wm.open_mainfile(filepath=str(BLEND))
bpy.context.preferences.filepaths.save_version = 0

# Keep only meshes; bake world transforms
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
for o in list(bpy.data.objects):
    if o.type != "MESH":
        bpy.data.objects.remove(o, do_unlink=True)

bpy.context.view_layer.update()
for o in meshes:
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw
bpy.context.view_layer.update()

bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.select_set(False)

# Ensure glass is visible/exportable
for o in meshes:
    o.hide_render = False
    o.hide_viewport = False
    o.hide_set(False)
    o.hide_select = False

mn, mx, size = bbox(meshes)
# ground
dz = -mn.z
for o in meshes:
    o.location.z += dz
bpy.context.view_layer.update()
for o in meshes:
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    o.select_set(False)

mn, mx, size = bbox(meshes)
log(f"pre-export size_mm={[round(x*1000,3) for x in size]} objects={len(meshes)}")

TEX.mkdir(exist_ok=True)
# Point image paths into textures/ for relative OBJ
for im in bpy.data.images:
    if im.source != "FILE":
        continue
    safe = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in Path(im.name).stem) + ".png"
    dest = TEX / safe
    try:
        if not im.packed_file:
            im.pack()
        im.filepath_raw = "//textures/" + safe
        im.file_format = "PNG"
        # save absolute then keep relative path in blend
        abs_dest = dest
        im.filepath_raw = str(abs_dest)
        im.save()
        im.filepath = "//textures/" + safe
        log(f"texture {safe}")
    except Exception as e:
        log(f"skip texture {im.name}: {e}")

bpy.ops.object.select_all(action="SELECT")
# deselect non-mesh just in case
for o in bpy.data.objects:
    o.select_set(o.type == "MESH")

bpy.ops.wm.obj_export(
    filepath=str(OBJ),
    export_selected_objects=True,
    forward_axis="NEGATIVE_Z",
    up_axis="Y",
    export_materials=True,
    path_mode="RELATIVE",
    export_triangulated_mesh=True,
)
log(f"Wrote {OBJ}")

# Fix mtllib line if needed
text = OBJ.read_text(encoding="utf-8", errors="ignore")
lines = text.splitlines()
fixed = []
for line in lines:
    if line.startswith("mtllib "):
        fixed.append("mtllib SnowGlobe_AI_Final.mtl")
    else:
        fixed.append(line)
OBJ.write_text("\n".join(fixed) + "\n", encoding="utf-8")

# Rename/copy mtl if exporter used another name
for p in FINAL.glob("*.mtl"):
    if p.name != "SnowGlobe_AI_Final.mtl":
        data = p.read_text(encoding="utf-8", errors="ignore")
        # rewrite map paths toward textures/
        out_lines = []
        for line in data.splitlines():
            if line.lower().startswith("map_"):
                parts = line.split(maxsplit=1)
                if len(parts) == 2:
                    fname = Path(parts[1].strip().replace("\\", "/")).name
                    # normalize spaces to underscore variants present in textures
                    out_lines.append(f"{parts[0]} textures/{fname}")
                else:
                    out_lines.append(line)
            else:
                out_lines.append(line)
        MTL.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
        if p.resolve() != MTL.resolve():
            p.unlink(missing_ok=True)
        log(f"Wrote {MTL}")

bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)

# Reimport verification
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=str(OBJ), forward_axis="NEGATIVE_Z", up_axis="Y", global_scale=1.0)
imp = [o for o in bpy.data.objects if o.type == "MESH"]
tris = 0
for o in imp:
    for p in o.data.polygons:
        if len(p.vertices) >= 3:
            tris += len(p.vertices) - 2
mn, mx, size = bbox(imp)
report = {
    "obj": str(OBJ),
    "mtl": str(MTL),
    "reimport_objects": len(imp),
    "reimport_triangles": tris,
    "reimport_size_mm": [round(x * 1000, 4) for x in size],
}
if VERIFY.exists():
    old = json.loads(VERIFY.read_text(encoding="utf-8"))
    old["obj_fix"] = report
    VERIFY.write_text(json.dumps(old, indent=2), encoding="utf-8")
else:
    VERIFY.write_text(json.dumps(report, indent=2), encoding="utf-8")
log(json.dumps(report, indent=2))
