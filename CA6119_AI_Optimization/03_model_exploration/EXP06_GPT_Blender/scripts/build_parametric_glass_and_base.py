"""
EXP06 — GPT/Agent + Blender hybrid: parametric glass cover + wood base.

Modeled from traditional report dimensions (mm), authored in Blender meters
(Metric, unit scale = 1). Separate objects for later AI-interior assembly.

This is Hybrid Modeling, NOT a pure image-to-3D result.
"""

from __future__ import annotations

import json
import math
import traceback
from datetime import datetime, timezone
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(r"D:\CA6119\CA6119_AI_Optimization")
EXP = ROOT / "03_model_exploration" / "EXP06_GPT_Blender"
OUT_BLEND = EXP / "raw_export" / "EXP06_parametric_glass_base.blend"
OUT_OBJ = EXP / "raw_export" / "EXP06_parametric_glass_base.obj"
SHOT = EXP / "screenshots"
NOTES = EXP / "notes" / "metrics_parametric.json"
RUN = EXP / "notes" / "run.md"

# Traditional report (mm)
GLASS_OD = 212.39
GLASS_H = 170.54
GLASS_WALL = 2.13
GLASS_OPENING_ID = 198.28
BASE_W = 237.04
BASE_H = 44.70
SEAT_INNER = 197.30
SEAT_OUTER = 208.04
SEAT_Z = 29.46  # rim support above wood underside


def mm(v: float) -> float:
    return v * 0.001


def log(msg: str) -> None:
    print(f"[exp06] {msg}", flush=True)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    sc.unit_settings.length_unit = "MILLIMETERS"
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = 1024
    sc.render.resolution_y = 1024
    sc.render.image_settings.file_format = "PNG"
    eevee = getattr(sc, "eevee", None)
    if eevee and hasattr(eevee, "use_raytracing"):
        try:
            eevee.use_raytracing = True
        except Exception:
            pass


def setup_world() -> None:
    world = bpy.data.worlds.new("EXP06World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.78, 0.80, 0.84, 1.0)
    bg.inputs[1].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])

    for name, energy, loc in [
        ("Key", 250.0, (0.45, -0.85, 0.55)),
        ("Fill", 80.0, (-0.65, 0.35, 0.40)),
        ("Rim", 60.0, (0.05, 0.90, 0.35)),
    ]:
        data = bpy.data.lights.new(name, "AREA")
        data.energy = energy
        data.size = 0.45
        obj = bpy.data.objects.new(name, data)
        obj.location = loc
        bpy.context.scene.collection.objects.link(obj)


def assign_glass_material(obj: bpy.types.Object) -> None:
    mat = bpy.data.materials.new("Glass_Cover_Mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 1.0
        elif "Transmission" in bsdf.inputs:
            bsdf.inputs["Transmission"].default_value = 1.0
        bsdf.inputs["IOR"].default_value = 1.45
        bsdf.inputs["Roughness"].default_value = 0.035
        bsdf.inputs["Base Color"].default_value = (0.95, 0.97, 1.0, 1.0)
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = 0.15
    mat.blend_method = "BLEND"
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def assign_wood_material(obj: bpy.types.Object) -> None:
    mat = bpy.data.materials.new("Wood_Base_Mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.35, 0.20, 0.10, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.55
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def create_glass_cover() -> bpy.types.Object:
    """Hollow dome approximated as thickened UV sphere hemisphere with open rim."""
    outer_r = mm(GLASS_OD * 0.5)
    inner_r = outer_r - mm(GLASS_WALL)
    opening_r = mm(GLASS_OPENING_ID * 0.5)

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=96,
        ring_count=48,
        radius=outer_r,
        location=(0.0, 0.0, 0.0),
    )
    outer = bpy.context.active_object
    outer.name = "Glass_Cover_Outer"

    # Keep upper hemisphere + a bit below equator for rim depth
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.object.mode_set(mode="OBJECT")

    # Delete lower verts to open the bottom (keep z >= -opening offset)
    # Rim sits near z=0 in local space after shift.
    mesh = outer.data
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(mesh)
    # Sphere centered at origin; cut below z = -0.02*r to leave opening
    cut_z = -outer_r * 0.08
    for v in list(bm.verts):
        if v.co.z < cut_z:
            bm.verts.remove(v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    # Solidify inward for wall thickness
    solid = outer.modifiers.new("Solidify", "SOLIDIFY")
    solid.thickness = mm(GLASS_WALL)
    solid.offset = -1.0  # inward
    bpy.context.view_layer.objects.active = outer
    bpy.ops.object.modifier_apply(modifier=solid.name)

    # Scale XY slightly so bottom opening ~ report ID (best-effort)
    # Measure current bottom loop radius
    coords = [outer.matrix_world @ Vector(c) for c in outer.bound_box]
    # Move so bottom rim is near z=0, dome up
    min_z = min(v.z for v in [outer.matrix_world @ Vector(c) for c in outer.bound_box])
    outer.location.z -= min_z

    # Traditional glass is taller than a pure hemisphere — scale Z to report height.
    bpy.context.view_layer.update()
    bb = [outer.matrix_world @ Vector(c) for c in outer.bound_box]
    cur_h = max(v.z for v in bb) - min(v.z for v in bb)
    if cur_h > 1e-9:
        outer.scale.z *= mm(GLASS_H) / cur_h
        bpy.ops.object.select_all(action="DESELECT")
        outer.select_set(True)
        bpy.context.view_layer.objects.active = outer
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bb = [outer.matrix_world @ Vector(c) for c in outer.bound_box]
        outer.location.z -= min(v.z for v in bb)

    # Name final object
    outer.name = "Glass_Cover"
    assign_glass_material(outer)
    log(f"Glass cover created; outer_r={outer_r*1000:.2f} mm wall={GLASS_WALL} mm target_h={GLASS_H} mm")
    return outer


def create_wood_base() -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=128,
        radius=mm(BASE_W * 0.5),
        depth=mm(BASE_H),
        location=(0.0, 0.0, mm(BASE_H * 0.5)),
    )
    base = bpy.context.active_object
    base.name = "Wood_Base"

    # Annular glass seat: boolean cut a shallow ring trench on top
    bpy.ops.mesh.primitive_torus_add(
        major_segments=96,
        minor_segments=24,
        major_radius=mm((SEAT_INNER + SEAT_OUTER) * 0.25),
        minor_radius=mm((SEAT_OUTER - SEAT_INNER) * 0.28),
        location=(0.0, 0.0, mm(SEAT_Z)),
    )
    cutter = bpy.context.active_object
    cutter.name = "SeatCutter"
    # Flatten torus a bit via scale
    cutter.scale = (1.05, 1.05, 0.35)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    bool_mod = base.modifiers.new("SeatBoolean", "BOOLEAN")
    bool_mod.operation = "DIFFERENCE"
    bool_mod.object = cutter
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

    assign_wood_material(base)
    log(f"Wood base created; W={BASE_W} mm H={BASE_H} mm")
    return base


def place_glass_on_seat(glass: bpy.types.Object, base: bpy.types.Object) -> None:
    # Put glass rim approximately on seat height
    glass_bb = [glass.matrix_world @ Vector(c) for c in glass.bound_box]
    glass_min_z = min(v.z for v in glass_bb)
    target_z = mm(SEAT_Z)
    glass.location.z += target_z - glass_min_z
    bpy.context.view_layer.update()


def mesh_stats(objs):
    v = e = f = t = 0
    names = []
    for obj in objs:
        if obj.type != "MESH":
            continue
        names.append(obj.name)
        me = obj.data
        v += len(me.vertices)
        e += len(me.edges)
        f += len(me.polygons)
        for p in me.polygons:
            n = len(p.vertices)
            if n >= 3:
                t += n - 2
    return {
        "mesh_object_count": len(names),
        "object_names": names,
        "vertex_count": v,
        "edge_count": e,
        "face_count": f,
        "triangle_count": t,
    }


def bbox_mm(objs):
    coords = []
    for obj in objs:
        if obj.type != "MESH":
            continue
        for c in obj.bound_box:
            coords.append(obj.matrix_world @ Vector(c))
    xs = [v.x for v in coords]
    ys = [v.y for v in coords]
    zs = [v.z for v in coords]
    return (
        (max(xs) - min(xs)) * 1000,
        (max(ys) - min(ys)) * 1000,
        (max(zs) - min(zs)) * 1000,
    )


def look_at(cam, target, loc):
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()


def render_views(objs) -> None:
    cam_data = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.data.lens = 50

    size = bbox_mm(objs)
    center = Vector((0.0, 0.0, mm(size[2] * 0.45)))
    dist = max(mm(max(size[0], size[1]) * 1.2), 0.35)
    views = {
        "oblique": center + Vector((dist * 0.7, -dist * 0.9, dist * 0.35)),
        "front": center + Vector((0.0, -dist, 0.02)),
        "right": center + Vector((dist, 0.0, 0.02)),
        "top": center + Vector((0.0, 0.0, dist * 1.2)),
    }
    SHOT.mkdir(parents=True, exist_ok=True)
    for name, loc in views.items():
        look_at(cam, center, loc)
        path = SHOT / f"exp06_parametric_{name}.png"
        bpy.context.scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        log(f"Wrote {path.name}")


def export_obj(objs) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    OUT_OBJ.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.obj_export(
        filepath=str(OUT_OBJ),
        export_selected_objects=True,
        forward_axis="NEGATIVE_Z",
        up_axis="Y",
        export_materials=True,
    )
    log(f"Exported {OUT_OBJ}")


def main() -> int:
    try:
        reset_scene()
        setup_world()
        base = create_wood_base()
        glass = create_glass_cover()
        place_glass_on_seat(glass, base)
        objs = [base, glass]
        st = mesh_stats(objs)
        size = bbox_mm(objs)
        render_views(objs)
        OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
        export_obj(objs)

        payload = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "method": "Hybrid Modeling — Blender Python parametric (LLM/agent assisted)",
            "not_pure_image_to_3d": True,
            "source_dimensions_mm": {
                "glass_od": GLASS_OD,
                "glass_h": GLASS_H,
                "glass_wall": GLASS_WALL,
                "glass_opening_id": GLASS_OPENING_ID,
                "base_w": BASE_W,
                "base_h": BASE_H,
                "seat_inner": SEAT_INNER,
                "seat_outer": SEAT_OUTER,
                "seat_z": SEAT_Z,
            },
            "bbox_mm": list(size),
            **st,
            "outputs": {
                "blend": str(OUT_BLEND),
                "obj": str(OUT_OBJ),
                "screenshots": str(SHOT),
            },
            "next_step": "Optionally boolean/place AI interior mesh (Hunyuan/Meshy) under glass as a separate hybrid assembly experiment",
        }
        NOTES.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        RUN.write_text(
            f"""# EXP06 GPT + Blender Python — run log

- Status: **Parametric glass + base complete**
- Method: Hybrid Modeling (Blender Python), **not** pure image-to-3D
- Goal: separable glass cover + wood base with approximate traditional dimensions
- Script: `scripts/build_parametric_glass_and_base.py`
- Objects: {', '.join(st['object_names'])}
- Triangles: {st['triangle_count']}
- BBox (mm): {size[0]:.2f} × {size[1]:.2f} × {size[2]:.2f}
- Outputs:
  - `{OUT_BLEND.name}`
  - `{OUT_OBJ.name}`
  - `screenshots/exp06_parametric_*.png`
- Cost: 0
- Note: Interior ornaments are **not** generated here; next optional step is to assemble an AI interior under this glass.
- Seed3D: deferred (VIP-gated on Jimeng)
""",
            encoding="utf-8",
        )
        log(f"Done. bbox_mm={size} tris={st['triangle_count']}")
        return 0
    except Exception:
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
