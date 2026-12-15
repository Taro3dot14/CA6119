"""
Step 5: multi-view / component reference renders + post-process Meshy & GPT-G.
Does not overwrite source baselines; writes under 04_optimization/.
"""

from __future__ import annotations

import json
import math
import shutil
import traceback
from datetime import datetime, timezone
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(r"D:\CA6119\CA6119_AI_Optimization")
TRAD_OBJ = ROOT / "01_reference" / "traditional_model" / "SnowGlobe_Complete.obj"
MESHY_OBJ = ROOT / "02_baseline" / "Meshy_6_Lite" / "SnowGlobe_AI_v0.1.0" / "SnowGlobe_AI.obj"
MESHY_TEX = ROOT / "02_baseline" / "Meshy_6_Lite" / "SnowGlobe_AI_v0.1.0" / "textures"
GPTG_BLEND = (
    ROOT
    / "03_model_exploration"
    / "EXP06_GPT_Blender"
    / "EXP06G_friend_account"
    / "comparison"
    / "scaled.blend"
)

OPT = ROOT / "04_optimization"
MV = OPT / "OPT01_multiview_refs"
COMP = OPT / "OPT02_component_refs"
MESHY_OPT = OPT / "OPT03_meshy_postprocess"
GPTG_OPT = OPT / "OPT04_gptg_postprocess"
NOTES = OPT / "notes"


def log(msg: str) -> None:
    print(f"[step5] {msg}", flush=True)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    sc.unit_settings.length_unit = "MILLIMETERS"
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = sc.render.resolution_y = 1024
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False


def setup_studio() -> bpy.types.Object:
    world = bpy.data.worlds.new("Step5World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.82, 0.84, 0.87, 1.0)
    bg.inputs[1].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])

    def add_light(name, energy, loc, size=0.4):
        data = bpy.data.lights.new(name=name, type="AREA")
        data.energy = energy
        data.size = size
        obj = bpy.data.objects.new(name, data)
        obj.location = loc
        bpy.context.scene.collection.objects.link(obj)

    add_light("Key", 280, (0.45, -0.85, 0.95), 0.55)
    add_light("Fill", 90, (-0.65, 0.35, 0.65), 0.65)
    add_light("Rim", 70, (0.05, 0.85, 0.55), 0.45)

    cam_data = bpy.data.cameras.new("Step5Cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("Step5Cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def import_obj(path: Path, scale: float, name: str) -> bpy.types.Collection:
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(
        filepath=str(path),
        forward_axis="NEGATIVE_Z",
        up_axis="Y",
        global_scale=scale,
    )
    imported = [o for o in bpy.data.objects if o not in before]
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    for obj in imported:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        coll.objects.link(obj)
    return coll


def iter_meshes(coll):
    for obj in coll.objects:
        if obj.type == "MESH":
            yield obj


def world_bbox(coll):
    coords = []
    for obj in iter_meshes(coll):
        if obj.hide_render:
            continue
        for corner in obj.bound_box:
            coords.append(obj.matrix_world @ Vector(corner))
    if not coords:
        return None
    xs, ys, zs = [v.x for v in coords], [v.y for v in coords], [v.z for v in coords]
    mn = Vector((min(xs), min(ys), min(zs)))
    mx = Vector((max(xs), max(ys), max(zs)))
    return {"min": mn, "max": mx, "size": mx - mn, "center": (mn + mx) * 0.5}


def look_at(cam, target, location):
    cam.location = location
    cam.rotation_euler = (target - location).to_track_quat("-Z", "Y").to_euler()


def frame_camera(cam, coll, view: str):
    bb = world_bbox(coll)
    center, size = bb["center"], bb["size"]
    half_h = max(size.z * 0.5, 0.05)
    half_w = max(max(size.x, size.y) * 0.5, 0.05)
    cam.data.type = "PERSP"
    cam.data.lens = 50
    cam.data.sensor_width = 36
    fov_y = 2.0 * math.atan((cam.data.sensor_width / cam.data.lens) * (9 / 16) / 2.0)
    dist = max(
        (half_h * 1.4) / max(math.tan(fov_y * 0.5), 1e-6),
        (half_w * 1.5) / max(math.tan(fov_y * 0.5 * (16 / 9)), 1e-6),
        0.4,
    )
    if view == "front":
        loc = Vector((center.x, center.y - dist, center.z + half_h * 0.05))
    elif view == "back":
        loc = Vector((center.x, center.y + dist, center.z + half_h * 0.05))
    elif view == "left":
        loc = Vector((center.x - dist, center.y, center.z + half_h * 0.05))
    elif view == "right":
        loc = Vector((center.x + dist, center.y, center.z + half_h * 0.05))
    elif view == "top":
        loc = Vector((center.x, center.y, center.z + dist * 1.2))
    elif view == "oblique":
        loc = Vector((center.x + dist * 0.7, center.y - dist * 0.85, center.z + half_h * 0.55))
    else:
        loc = Vector((center.x, center.y - dist, center.z))
    look_at(cam, center, loc)


def render_to(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    log(f"Wrote {path}")


def ground_and_center(coll):
    bb = world_bbox(coll)
    for obj in coll.objects:
        obj.location.x -= bb["center"].x
        obj.location.y -= bb["center"].y
        obj.location.z -= bb["min"].z
    bpy.context.view_layer.update()


def set_hide(obj, hide: bool):
    obj.hide_render = hide
    obj.hide_viewport = hide
    obj.hide_set(hide)


def find_by_keywords(coll, keywords):
    hits = []
    for obj in iter_meshes(coll):
        n = obj.name.lower()
        if any(k in n for k in keywords):
            hits.append(obj)
    return hits


def mesh_stats(coll):
    verts = tris = objs = 0
    for obj in iter_meshes(coll):
        objs += 1
        me = obj.data
        verts += len(me.vertices)
        for p in me.polygons:
            if len(p.vertices) >= 3:
                tris += len(p.vertices) - 2
    bb = world_bbox(coll)
    size = bb["size"]
    return {
        "mesh_objects": objs,
        "vertices": verts,
        "triangles": tris,
        "size_mm": [round(size.x * 1000, 3), round(size.y * 1000, 3), round(size.z * 1000, 3)],
    }


# ---------- 5.1 / 5.2 reference renders ----------

def render_traditional_refs():
    reset_scene()
    cam = setup_studio()
    trad = import_obj(TRAD_OBJ, 0.001, "Traditional")
    ground_and_center(trad)

    views = ["front", "back", "left", "right", "top", "oblique"]
    for v in views:
        frame_camera(cam, trad, v)
        render_to(MV / f"trad_{v}.png")

    # 5.2 interior (hide glass)
    glass = find_by_keywords(trad, ["glass", "cover", "dome"])
    for g in glass:
        set_hide(g, True)
    frame_camera(cam, trad, "front")
    render_to(COMP / "interior_assembly_front.png")
    frame_camera(cam, trad, "oblique")
    render_to(COMP / "interior_assembly_oblique.png")
    for g in glass:
        set_hide(g, False)

    # glass only
    non_glass = [o for o in iter_meshes(trad) if o not in glass]
    for o in non_glass:
        set_hide(o, True)
    frame_camera(cam, trad, "front")
    render_to(COMP / "glass_only_front.png")
    frame_camera(cam, trad, "oblique")
    render_to(COMP / "glass_only_oblique.png")

    # opaque grey glass reference (geometry cue without transparency)
    for g in glass:
        set_hide(g, False)
        mat = bpy.data.materials.new(f"GreyGlass_{g.name}")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (0.55, 0.55, 0.55, 1)
        bsdf.inputs["Roughness"].default_value = 0.45
        if "Transmission Weight" in bsdf.inputs:
            bsdf.inputs["Transmission Weight"].default_value = 0.0
        g.data.materials.clear()
        g.data.materials.append(mat)
    for o in non_glass:
        set_hide(o, True)
    frame_camera(cam, trad, "front")
    render_to(COMP / "glass_opaque_grey_front.png")
    for o in non_glass:
        set_hide(o, False)

    # copy shared input for convenience
    shared = ROOT / "03_model_exploration" / "_shared" / "input.png"
    if shared.exists():
        shutil.copy2(shared, MV / "single_view_input.png")
        shutil.copy2(shared, COMP / "single_view_input.png")

    meta = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": str(TRAD_OBJ),
        "multiview": [f"trad_{v}.png" for v in views],
        "component": [
            "interior_assembly_front.png",
            "interior_assembly_oblique.png",
            "glass_only_front.png",
            "glass_only_oblique.png",
            "glass_opaque_grey_front.png",
        ],
    }
    (MV / "manifest.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    (COMP / "manifest.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    log("Traditional multi-view + component refs done")


# ---------- 5.3 Meshy post-process ----------

def improve_meshy_glass(obj):
    """Prefer transmission glass; keep alpha map as fallback."""
    for slot in obj.material_slots:
        mat = slot.material
        if not mat or not mat.use_nodes:
            continue
        nt = mat.node_tree
        nodes, links = nt.nodes, nt.links
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf:
            continue
        # Heuristic: materials that already use alpha / transmission toward dome
        name = mat.name.lower()
        uses_alpha = any(l.to_node == bsdf and "Alpha" in l.to_socket.name for l in links)
        if uses_alpha or "glass" in name or "dome" in name or True:
            # Strengthen glass-like behavior on the single fused material carefully:
            # only bump transmission if alpha linkage exists or base is bright.
            base = bsdf.inputs["Base Color"].default_value
            bright = (base[0] + base[1] + base[2]) / 3.0 > 0.55
            if "Transmission Weight" in bsdf.inputs:
                if uses_alpha or bright:
                    bsdf.inputs["Transmission Weight"].default_value = max(
                        bsdf.inputs["Transmission Weight"].default_value, 0.85
                    )
            if "IOR" in bsdf.inputs:
                bsdf.inputs["IOR"].default_value = 1.45
            if "Roughness" in bsdf.inputs:
                bsdf.inputs["Roughness"].default_value = min(bsdf.inputs["Roughness"].default_value, 0.08)
            mat.blend_method = "HASHED"
            if hasattr(mat, "shadow_method"):
                mat.shadow_method = "HASHED"
            # EEVEE Next settings
            if hasattr(mat, "surface_render_method"):
                try:
                    mat.surface_render_method = "DITHERED"
                except Exception:
                    pass


def split_loose_parts_copy(obj, parent_coll):
    """Try Separate by Loose Parts on a duplicate; may yield 1 piece if fused."""
    bpy.ops.object.select_all(action="DESELECT")
    dup = obj.copy()
    dup.data = obj.data.copy()
    parent_coll.objects.link(dup)
    set_hide(dup, False)
    bpy.context.view_layer.objects.active = dup
    dup.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="LOOSE")
    bpy.ops.object.mode_set(mode="OBJECT")
    parts = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    return parts


def postprocess_meshy():
    reset_scene()
    cam = setup_studio()
    # before
    before = import_obj(MESHY_OBJ, 1.0, "Meshy_Before")
    ground_and_center(before)
    # ensure textures path resolution by opening from original folder context
    stats_before = mesh_stats(before)
    frame_camera(cam, before, "front")
    render_to(MESHY_OPT / "before" / "front.png")
    frame_camera(cam, before, "oblique")
    render_to(MESHY_OPT / "before" / "oblique.png")
    frame_camera(cam, before, "back")
    render_to(MESHY_OPT / "before" / "back.png")

    # work on duplicate scene content
    after_coll = bpy.data.collections.new("Meshy_After")
    bpy.context.scene.collection.children.link(after_coll)
    src = next(iter_meshes(before))
    # hide before for after renders
    for o in before.objects:
        set_hide(o, True)

    dup = src.copy()
    dup.data = src.data.copy()
    after_coll.objects.link(dup)
    set_hide(dup, False)
    # materials are shared; copy materials for safe edit
    new_mats = []
    for mat in list(dup.data.materials):
        if mat:
            new_mats.append(mat.copy())
        else:
            new_mats.append(None)
    dup.data.materials.clear()
    for m in new_mats:
        dup.data.materials.append(m)

    improve_meshy_glass(dup)
    # separate in place on dup (already in after_coll)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = dup
    dup.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="LOOSE")
    bpy.ops.object.mode_set(mode="OBJECT")
    loose = [o for o in after_coll.objects if o.type == "MESH"]
    # remove the unsplit dup if separate created others; keep all resulting meshes
    if len(loose) > 1:
        # delete original dup if still present and not in loose? separate replaces selection
        pass
    # Re-collect meshes in after_coll
    after_meshes = list(iter_meshes(after_coll))
    # If separate left only 1, record that
    ground_and_center(after_coll)

    stats_after = mesh_stats(after_coll)
    frame_camera(cam, after_coll, "front")
    render_to(MESHY_OPT / "after" / "front.png")
    frame_camera(cam, after_coll, "oblique")
    render_to(MESHY_OPT / "after" / "oblique.png")
    frame_camera(cam, after_coll, "back")
    render_to(MESHY_OPT / "after" / "back.png")

    out_blend = MESHY_OPT / "Meshy6Lite_v01_post.blend"
    out_obj = MESHY_OPT / "Meshy6Lite_v01_post.obj"
    bpy.ops.wm.obj_export(
        filepath=str(out_obj),
        forward_axis="NEGATIVE_Z",
        up_axis="Y",
        export_materials=True,
        path_mode="COPY",
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend), compress=True)

    report = {
        "target": "meshy6lite_v01",
        "operations": [
            "Copy materials; increase Principled transmission/IOR; hashed blend for EEVEE",
            "Attempt mesh.separate(LOOSE) on duplicate",
        ],
        "loose_parts_after_separate": len(list(iter_meshes(after_coll))),
        "before": stats_before,
        "after": stats_after,
        "note": "Separate-by-loose often fails on Meshy fused snow-globe; glass fix is material-level.",
        "outputs": {"blend": str(out_blend), "obj": str(out_obj)},
    }
    (MESHY_OPT / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    log(f"Meshy post-process done; loose parts={report['loose_parts_after_separate']}")
    return report


# ---------- 5.3 GPT-G post-process ----------

MAJOR_RULES = [
    ("Glass_Cover", ["glass", "blown", "dome", "cloche", "crystal"]),
    ("Wood_Base", ["plinth", "walnut", "base", "pedestal"]),
    ("Snow_Insert", ["snow", "snowbank", "snowball"]),
    ("Tree_Left", []),  # assigned by x later among trees
    ("Tree_Right", []),
    ("Bunny", ["body", "head", "ear", "hat", "scarf", "pom", "cotton", "chocolate", "candied", "nose", "eye", "button", "tail", "crown", "brim", "fold", "collar", "knot"]),
    ("Gift_Group", ["keepsake", "bow", "satin", "lid", "box", "gift", "argyle", "holly", "candy", "ribbon"]),
]


def postprocess_gptg():
    reset_scene()
    # open sealed scaled blend for full materials
    bpy.ops.wm.open_mainfile(filepath=str(GPTG_BLEND))
    bpy.context.preferences.filepaths.save_version = 0
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = sc.render.resolution_y = 1024

    # collect mesh objects (exclude lights/cameras)
    meshes = [o for o in sc.objects if o.type == "MESH"]
    # before shots
    cam = sc.camera
    if cam is None:
        cam = setup_studio()

    # Build a temporary collection for framing all product meshes
    prod = bpy.data.collections.new("Product_All")
    sc.collection.children.link(prod)
    for o in meshes:
        if o.name not in prod.objects:
            try:
                prod.objects.link(o)
            except RuntimeError:
                pass

    def shot(tag, folder):
        # simple framing using product bbox
        bb = world_bbox(prod)
        if bb is None:
            return
        center, size = bb["center"], bb["size"]
        dist = max(size.x, size.z) * 2.2
        look_at(cam, center, Vector((center.x, center.y - dist, center.z + size.z * 0.05)))
        render_to(folder / "front.png")
        look_at(
            cam,
            center,
            Vector((center.x + dist * 0.7, center.y - dist * 0.85, center.z + size.z * 0.45)),
        )
        render_to(folder / "oblique.png")
        look_at(cam, center, Vector((center.x, center.y + dist, center.z + size.z * 0.05)))
        render_to(folder / "back.png")

    shot("before", GPTG_OPT / "before")

    # Create major collections and re-link
    majors = {}
    for name, _ in MAJOR_RULES:
        c = bpy.data.collections.new(name)
        sc.collection.children.link(c)
        majors[name] = c

    # First pass keyword assignment
    assigned = set()
    tree_candidates = []
    for obj in meshes:
        n = obj.name.lower()
        if any(k in n for k in ["tier", "trunk", "garland", "bauble", "topper", "bough", "fir", "pine"]):
            tree_candidates.append(obj)
            continue
        placed = False
        for mname, keys in MAJOR_RULES:
            if not keys:
                continue
            if any(k in n for k in keys):
                # unlink from other user collections except scene master carefully
                majors[mname].objects.link(obj) if obj.name not in majors[mname].objects else None
                try:
                    majors[mname].objects.link(obj)
                except RuntimeError:
                    pass
                assigned.add(obj.name)
                placed = True
                break
        if not placed and obj.name not in assigned:
            # leave for leftovers
            pass

    # Split trees by X centroid
    if tree_candidates:
        xs = []
        for obj in tree_candidates:
            bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
            xs.append((obj, sum(v.x for v in bb) / len(bb)))
        xs.sort(key=lambda t: t[1])
        mid = len(xs) // 2
        # left = smaller x in Blender? traditional left tree is +x or -x depending on view; use lower x as Tree_Left
        for obj, _ in xs[: mid if mid else 1]:
            try:
                majors["Tree_Left"].objects.link(obj)
            except RuntimeError:
                pass
            assigned.add(obj.name)
        for obj, _ in xs[mid if mid else 1 :]:
            try:
                majors["Tree_Right"].objects.link(obj)
            except RuntimeError:
                pass
            assigned.add(obj.name)

    leftover = bpy.data.collections.new("Other_Details")
    sc.collection.children.link(leftover)
    for obj in meshes:
        if obj.name not in assigned:
            try:
                leftover.objects.link(obj)
            except RuntimeError:
                pass

    # Ensure glass uses transmission-friendly settings
    for obj in list(majors["Glass_Cover"].objects):
        for slot in obj.material_slots:
            mat = slot.material
            if not mat or not mat.use_nodes:
                continue
            bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not bsdf:
                continue
            if "Transmission Weight" in bsdf.inputs:
                bsdf.inputs["Transmission Weight"].default_value = max(
                    bsdf.inputs["Transmission Weight"].default_value, 0.95
                )
            if "IOR" in bsdf.inputs:
                bsdf.inputs["IOR"].default_value = 1.45
            if "Roughness" in bsdf.inputs:
                bsdf.inputs["Roughness"].default_value = min(bsdf.inputs["Roughness"].default_value, 0.05)
            mat.blend_method = "HASHED"

    shot("after", GPTG_OPT / "after")

    # Interior after (hide glass collection)
    for obj in majors["Glass_Cover"].objects:
        set_hide(obj, True)
    bb = world_bbox(prod)
    center, size = bb["center"], bb["size"]
    dist = max(size.x, size.z) * 2.2
    look_at(
        cam,
        center,
        Vector((center.x + dist * 0.5, center.y - dist * 0.9, center.z + size.z * 0.35)),
    )
    render_to(GPTG_OPT / "after" / "interior.png")
    for obj in majors["Glass_Cover"].objects:
        set_hide(obj, False)

    out_blend = GPTG_OPT / "EXP06G_post.blend"
    out_obj = GPTG_OPT / "EXP06G_post.obj"
    # export only meshes
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:
        obj.select_set(True)
    bpy.ops.wm.obj_export(
        filepath=str(out_obj),
        forward_axis="NEGATIVE_Z",
        up_axis="Y",
        export_selected_objects=True,
        export_materials=True,
        path_mode="COPY",
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend), compress=True)

    counts = {name: len(list(c.objects)) for name, c in majors.items()}
    counts["Other_Details"] = len(list(leftover.objects))
    report = {
        "target": "gpt_blender_exp06g",
        "operations": [
            "Group meshes into major collections (Glass, Base, Snow, Trees L/R, Bunny, Gifts)",
            "Tune glass Principled transmission/IOR",
            "Export organized BLEND/OBJ without altering source sealed files",
        ],
        "collection_object_counts": counts,
        "mesh_objects": len(meshes),
        "outputs": {"blend": str(out_blend), "obj": str(out_obj)},
        "label": "Post-processed GPT+Blender EXP06G (still Hybrid/procedural origin)",
    }
    (GPTG_OPT / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    log(f"GPT-G post-process done; collections={counts}")
    return report


def main():
    NOTES.mkdir(parents=True, exist_ok=True)
    render_traditional_refs()
    meshy_report = postprocess_meshy()
    gptg_report = postprocess_gptg()
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "selected_for_optimization": ["meshy6lite_v01", "gpt_blender_exp06g"],
        "skipped_as_primary_optimize": ["hunyuan_studio_v36"],
        "skip_reason_hunyuan": "Weaker/incomplete glass relative to Meshy/G; keep as Step3/4 comparison only.",
        "meshy": meshy_report,
        "gptg": gptg_report,
    }
    (NOTES / "step5_reports.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    log("Step5 automation complete")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        raise
