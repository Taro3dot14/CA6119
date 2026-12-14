"""Fix traditional glass materials for Eevee visibility, then re-render key views."""

from __future__ import annotations

import math
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Vector

BLEND = Path(r"D:\CA6119\CA6119_AI_Optimization\02_baseline\SnowGlobe_Baseline_Compare.blend")
SHOT_DIR = Path(r"D:\CA6119\CA6119_AI_Optimization\05_evaluation\screenshots\baseline")


def log(msg: str) -> None:
    print(f"[glassfix] {msg}", flush=True)


def fix_glass_materials(trad_coll) -> int:
    fixed = 0
    for obj in trad_coll.objects:
        if obj.type != "MESH":
            continue
        for slot in obj.material_slots:
            mat = slot.material
            if mat is None:
                continue
            name_l = mat.name.lower()
            obj_l = obj.name.lower()
            is_glass = ("glass" in name_l) or ("glass" in obj_l) or ("cover" in obj_l and "wood" not in obj_l)
            if not is_glass:
                # Also treat high-transmission-looking materials linked only to Glass_Cover
                if obj.name == "Glass_Cover":
                    is_glass = True
            if not is_glass:
                continue
            mat.use_nodes = True
            nt = mat.node_tree
            principled = None
            for node in nt.nodes:
                if node.type == "BSDF_PRINCIPLED":
                    principled = node
                    break
            if principled is None:
                continue
            # Blender 4.x uses Transmission Weight
            if "Transmission Weight" in principled.inputs:
                principled.inputs["Transmission Weight"].default_value = 1.0
            elif "Transmission" in principled.inputs:
                principled.inputs["Transmission"].default_value = 1.0
            if "IOR" in principled.inputs:
                principled.inputs["IOR"].default_value = 1.45
            if "Roughness" in principled.inputs:
                principled.inputs["Roughness"].default_value = 0.035
            if "Alpha" in principled.inputs:
                principled.inputs["Alpha"].default_value = 1.0
            mat.blend_method = "HASHED"
            if hasattr(mat, "shadow_method"):
                mat.shadow_method = "HASHED"
            # Eevee Next raytracing helps glass
            fixed += 1
            log(f"Adjusted glass material '{mat.name}' on '{obj.name}'")
    return fixed


def enable_eevee_raytracing() -> None:
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    eevee = getattr(scene, "eevee", None)
    if eevee is None:
        return
    for attr, value in [
        ("use_raytracing", True),
        ("ray_tracing_method", "SCREEN"),
    ]:
        if hasattr(eevee, attr):
            try:
                setattr(eevee, attr, value)
            except Exception:
                pass


def get_collection(name: str):
    return bpy.data.collections.get(name)


def iter_visible_meshes(collections):
    for coll in collections:
        for obj in coll.objects:
            if obj.type == "MESH" and not obj.hide_render:
                yield obj


def combined_bbox(collections):
    coords = []
    for obj in iter_visible_meshes(collections):
        for corner in obj.bound_box:
            coords.append(obj.matrix_world @ Vector(corner))
    if not coords:
        return None
    xs = [v.x for v in coords]
    ys = [v.y for v in coords]
    zs = [v.z for v in coords]
    min_v = Vector((min(xs), min(ys), min(zs)))
    max_v = Vector((max(xs), max(ys), max(zs)))
    return {"size": max_v - min_v, "center": (min_v + max_v) * 0.5}


def set_visible(trad, ai, show_trad: bool, show_ai: bool) -> None:
    for obj in trad.objects:
        obj.hide_viewport = not show_trad
        obj.hide_render = not show_trad
        obj.hide_set(not show_trad)
    for obj in ai.objects:
        obj.hide_viewport = not show_ai
        obj.hide_render = not show_ai
        obj.hide_set(not show_ai)


def look_at(cam, target: Vector, location: Vector) -> None:
    cam.location = location
    cam.rotation_euler = (target - location).to_track_quat("-Z", "Y").to_euler()


def frame_camera(cam, collections, view: str) -> None:
    bb = combined_bbox(collections)
    if bb is None:
        return
    center = bb["center"]
    size = bb["size"]
    half_h = max(size.z * 0.5, 0.05)
    half_w = max(max(size.x, size.y) * 0.5, 0.05)
    cam.data.lens = 50
    cam.data.sensor_width = 36
    fov_y = 2.0 * math.atan((cam.data.sensor_width / cam.data.lens) * (9 / 16) / 2.0)
    dist_h = (half_h * 1.35) / max(math.tan(fov_y * 0.5), 1e-6)
    dist_w = (half_w * 1.45) / max(math.tan(fov_y * 0.5 * (16 / 9)), 1e-6)
    dist = max(dist_h, dist_w, 0.45)
    if view == "front":
        loc = Vector((center.x, center.y - dist, center.z + half_h * 0.05))
    elif view == "back":
        loc = Vector((center.x, center.y + dist, center.z + half_h * 0.05))
    elif view == "right":
        loc = Vector((center.x + dist, center.y, center.z + half_h * 0.05))
    elif view == "top":
        loc = Vector((center.x, center.y, center.z + dist * 1.15))
    else:
        loc = Vector((center.x + dist * 0.70, center.y - dist * 0.85, center.z + half_h * 0.55))
    look_at(cam, center, loc)


def render_to(path: Path) -> None:
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    log(f"Wrote {path}")


def main() -> int:
    try:
        bpy.ops.wm.open_mainfile(filepath=str(BLEND))
        enable_eevee_raytracing()
        trad = get_collection("Traditional")
        ai = get_collection("AI_Meshy6Lite_v01")
        cam = bpy.context.scene.camera
        if trad is None or ai is None or cam is None:
            raise RuntimeError("Missing collection/camera")

        n = fix_glass_materials(trad)
        log(f"Glass materials adjusted: {n}")

        # Also ensure AI alpha-connected materials use blend
        for obj in ai.objects:
            for slot in obj.material_slots:
                mat = slot.material
                if mat is None:
                    continue
                mat.blend_method = "HASHED"

        set_visible(trad, ai, True, True)
        for view in ("oblique", "front", "top"):
            frame_camera(cam, [trad, ai], view)
            render_to(SHOT_DIR / f"compare_{view}.png")

        set_visible(trad, ai, True, False)
        for view in ("oblique", "front", "back", "right", "top"):
            frame_camera(cam, [trad], view)
            render_to(SHOT_DIR / f"traditional_{view}.png")

        set_visible(trad, ai, False, True)
        for view in ("oblique", "front", "back", "right", "top"):
            frame_camera(cam, [ai], view)
            render_to(SHOT_DIR / f"ai_meshy6lite_v01_{view}.png")

        # Extra: traditional without glass for interior evidence
        set_visible(trad, ai, True, False)
        glass = trad.objects.get("Glass_Cover")
        if glass is not None:
            glass.hide_render = True
            glass.hide_viewport = True
            glass.hide_set(True)
            frame_camera(cam, [trad], "oblique")
            render_to(SHOT_DIR / "traditional_oblique_no_glass.png")
            frame_camera(cam, [trad], "front")
            render_to(SHOT_DIR / "traditional_front_no_glass.png")
            glass.hide_render = False
            glass.hide_viewport = False
            glass.hide_set(False)

        set_visible(trad, ai, True, True)
        frame_camera(cam, [trad, ai], "oblique")
        bpy.ops.wm.save_mainfile()
        log("Done")
        return 0
    except Exception:
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
