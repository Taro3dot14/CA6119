"""Export 200 mm OBJ from restored final BLEND using world-transform bake (Step7 method)."""

from __future__ import annotations

import json
from pathlib import Path

import bpy
from mathutils import Vector

FINAL = Path(r"D:\CA6119\CA6119_AI_Optimization\06_final_model")
BLEND = FINAL / "SnowGlobe_AI_Final.blend"
OBJ = FINAL / "SnowGlobe_AI_Final.obj"
MTL = FINAL / "SnowGlobe_AI_Final.mtl"
VERIFY = FINAL / "reimport_check.json"


def log(m):
    print(f"[step8-export] {m}", flush=True)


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

# Drop lights/cameras from export selection clutter but keep parents until bake
loaded = list(bpy.data.objects)
bpy.context.view_layer.update()
meshes = [o for o in loaded if o.type == "MESH"]
for o in meshes:
    o.hide_render = False
    o.hide_viewport = False
    o.hide_set(False)
    o.hide_select = False
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw
bpy.context.view_layer.update()

# Remove non-mesh
for o in list(bpy.data.objects):
    if o.type != "MESH":
        bpy.data.objects.remove(o, do_unlink=True)

mn, mx, size = bbox(meshes)
log(f"baked size_mm={[round(x*1000,3) for x in size]}")
assert abs(size.z * 1000 - 200) < 1.0, size

bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)

bpy.ops.wm.obj_export(
    filepath=str(OBJ),
    export_selected_objects=True,
    forward_axis="NEGATIVE_Z",
    up_axis="Y",
    export_materials=True,
    path_mode="RELATIVE",
    export_triangulated_mesh=True,
)

text = OBJ.read_text(encoding="utf-8", errors="ignore").splitlines()
out = []
for line in text:
    if line.startswith("mtllib "):
        out.append("mtllib SnowGlobe_AI_Final.mtl")
    else:
        out.append(line)
OBJ.write_text("\n".join(out) + "\n", encoding="utf-8")

# Normalize mtl filename
for p in FINAL.glob("*.mtl"):
    if p.name in {"SnowGlobe_AI_Final.mtl", "_ref_scaled_from_seal.mtl"}:
        continue
    p.replace(MTL) if False else None
    data = p.read_text(encoding="utf-8", errors="ignore")
    MTL.write_text(data, encoding="utf-8")
    if p.resolve() != MTL.resolve():
        p.unlink(missing_ok=True)

# Reimport check
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=str(OBJ), forward_axis="NEGATIVE_Z", up_axis="Y", global_scale=1.0)
imp = [o for o in bpy.data.objects if o.type == "MESH"]
tris = sum(len(p.vertices) - 2 for o in imp for p in o.data.polygons if len(p.vertices) >= 3)
mn, mx, size = bbox(imp)
report = {
    "reimport_objects": len(imp),
    "reimport_triangles": tris,
    "reimport_size_mm": [round(x * 1000, 4) for x in size],
    "obj": str(OBJ),
    "mtl": str(MTL),
    "ok_height_200": abs(size.z * 1000 - 200) < 0.5,
}
old = {}
if VERIFY.exists():
    old = json.loads(VERIFY.read_text(encoding="utf-8"))
old["obj_fix"] = report
# refresh primary fields for consumers
old["obj_reimport_mesh_objects"] = report["reimport_objects"]
old["obj_reimport_triangles"] = report["reimport_triangles"]
old["obj_reimport_size_mm"] = report["reimport_size_mm"]
old["triangle_delta"] = report["reimport_triangles"] - old.get("source_triangles", report["reimport_triangles"])
VERIFY.write_text(json.dumps(old, indent=2), encoding="utf-8")
log(json.dumps(report, indent=2))
assert report["ok_height_200"]
assert report["reimport_objects"] == 69
