"""Re-render baseline views with more conservative framing."""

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
    print(f"[rerender] {msg}", flush=True)


def get_collection(name: str):
    return bpy.data.collections.get(name)


def iter_visible_meshes(collections):
    for coll in collections:
        if coll is None:
            continue
        for obj in coll.objects:
            if obj.type != "MESH":
                continue
            if obj.hide_render:
                continue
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
    return {
        "min": min_v,
        "max": max_v,
        "size": max_v - min_v,
        "center": (min_v + max_v) * 0.5,
    }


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
    direction = target - location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def frame_camera(cam, collections, view: str) -> None:
    bb = combined_bbox(collections)
    if bb is None:
        return
    center = bb["center"].copy()
    size = bb["size"]
    # Prefer fitting the full height with margin
    half_h = max(size.z * 0.5, 0.05)
    half_w = max(max(size.x, size.y) * 0.5, 0.05)
    # 50mm on 36mm sensor ~ 27 deg vertical FOV half-angle approx
    cam.data.type = "PERSP"
    cam.data.lens = 50
    cam.data.sensor_width = 36
    fov_y = 2.0 * math.atan((cam.data.sensor_width / cam.data.lens) * (9 / 16) / 2.0)
    # distance so that height fits with 25% margin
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
    elif view == "oblique":
        loc = Vector(
            (
                center.x + dist * 0.70,
                center.y - dist * 0.85,
                center.z + half_h * 0.55,
            )
        )
    else:
        loc = Vector((center.x, center.y - dist, center.z))
    look_at(cam, center, loc)
    log(f"{view}: center={tuple(round(c,3) for c in center)} dist={dist:.3f}m")


def render_to(path: Path) -> None:
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    log(f"Wrote {path}")


def main() -> int:
    try:
        bpy.ops.wm.open_mainfile(filepath=str(BLEND))
        scene = bpy.context.scene
        scene.render.resolution_x = 1280
        scene.render.resolution_y = 720
        scene.render.resolution_percentage = 100
        cam = scene.camera
        if cam is None:
            raise RuntimeError("No camera in baseline blend")

        trad = get_collection("Traditional")
        ai = get_collection("AI_Meshy6Lite_v01")
        if trad is None or ai is None:
            raise RuntimeError("Missing collections")

        SHOT_DIR.mkdir(parents=True, exist_ok=True)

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

        set_visible(trad, ai, True, True)
        frame_camera(cam, [trad, ai], "oblique")
        bpy.ops.wm.save_mainfile()
        log("Re-render complete")
        return 0
    except Exception:
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
