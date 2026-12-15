"""
EXP06 — Pure GPT/Agent + Blender: complete 9-part Christmas snow globe.

Hybrid Modeling / procedural CAD-style reconstruction from traditional report
dimensions. NOT pure image-to-3D. Aims for separable parts + richer detail
(tree ornaments, garlands, stars, gift bows, bunny stylization, snow recesses).
"""

from __future__ import annotations

import json
import math
import traceback
from datetime import datetime, timezone
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(r"D:\CA6119\CA6119_AI_Optimization")
EXP = ROOT / "03_model_exploration" / "EXP06_GPT_Blender"
OUT_DIR = EXP / "raw_export"
OUT_BLEND = OUT_DIR / "EXP06_complete_snowglobe.blend"
OUT_OBJ = OUT_DIR / "EXP06_complete_snowglobe.obj"
SHOT = EXP / "screenshots"
NOTES = EXP / "notes" / "metrics_complete.json"
RUN = EXP / "notes" / "run.md"

# Report dims (mm). Z=0 at wood underside.
DIM = {
    "Glass_Cover": (212.39, 212.39, 170.54),
    "Wood_Base": (237.04, 237.04, 44.70),
    "Snow_Insert": (197.24, 197.25, 31.47),
    "Tree_Left": (82.27, 79.95, 109.14),
    "Tree_Right": (68.65, 69.61, 91.53),
    "Bunny": (43.01, 34.94, 64.97),
    "Gift_Left": (30.95, 30.96, 25.51),
    "Gift_Right": (26.03, 26.04, 21.47),
    "Gift_Front": (23.20, 23.19, 20.67),
}
GLASS_WALL = 2.13
GLASS_OPENING_ID = 198.28
SEAT_INNER = 197.30
SEAT_OUTER = 208.04
SEAT_Z = 29.46


def mm(v: float) -> float:
    return v * 0.001


def log(msg: str) -> None:
    print(f"[exp06-full] {msg}", flush=True)


def reset_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    sc.unit_settings.length_unit = "MILLIMETERS"
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.render.image_settings.file_format = "PNG"
    eevee = getattr(sc, "eevee", None)
    if eevee and hasattr(eevee, "use_raytracing"):
        try:
            eevee.use_raytracing = True
        except Exception:
            pass


def setup_world() -> None:
    world = bpy.data.worlds.new("W")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.75, 0.78, 0.82, 1.0)
    bg.inputs[1].default_value = 1.05
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    for name, e, loc in [
        ("Key", 320, (0.5, -0.9, 0.55)),
        ("Fill", 110, (-0.7, 0.4, 0.4)),
        ("Rim", 90, (0.1, 0.95, 0.35)),
    ]:
        d = bpy.data.lights.new(name, "AREA")
        d.energy = e
        d.size = 0.5
        o = bpy.data.objects.new(name, d)
        o.location = loc
        bpy.context.scene.collection.objects.link(o)


def mat(name: str, color, rough=0.4, trans=0.0, ior=1.45, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    if b:
        b.inputs["Base Color"].default_value = (*color, 1.0)
        b.inputs["Roughness"].default_value = rough
        if "Metallic" in b.inputs:
            b.inputs["Metallic"].default_value = metal
        if trans > 0:
            if "Transmission Weight" in b.inputs:
                b.inputs["Transmission Weight"].default_value = trans
            elif "Transmission" in b.inputs:
                b.inputs["Transmission"].default_value = trans
            b.inputs["IOR"].default_value = ior
            if "Alpha" in b.inputs:
                b.inputs["Alpha"].default_value = max(0.08, 1.0 - trans * 0.85)
            m.blend_method = "BLEND"
    return m


def link(obj: bpy.types.Object, material: bpy.types.Material | None = None) -> bpy.types.Object:
    bpy.context.scene.collection.objects.link(obj)
    if material:
        if obj.data.materials:
            obj.data.materials[0] = material
        else:
            obj.data.materials.append(material)
    return obj


def apply_all(obj: bpy.types.Object) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def join_selected(name: str, material: bpy.types.Material | None = None) -> bpy.types.Object:
    bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    if material:
        obj.data.materials.clear()
        obj.data.materials.append(material)
    return obj


def set_origin_geometry(obj: bpy.types.Object) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")


def bbox_size_mm(obj: bpy.types.Object):
    coords = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [v.x for v in coords]
    ys = [v.y for v in coords]
    zs = [v.z for v in coords]
    return (
        (max(xs) - min(xs)) * 1000,
        (max(ys) - min(ys)) * 1000,
        (max(zs) - min(zs)) * 1000,
        min(zs),
        max(zs),
    )


def fit_object_to_dims(obj: bpy.types.Object, target_mm, bottom_z_mm: float) -> None:
    """Uniform XY scale + Z scale to match report W/D/H; place bottom at bottom_z_mm."""
    apply_all(obj)
    w, d, h, min_z, _ = bbox_size_mm(obj)
    tw, td, th = target_mm
    sx = (tw / w) if w > 1e-6 else 1.0
    sy = (td / d) if d > 1e-6 else 1.0
    sz = (th / h) if h > 1e-6 else 1.0
    # keep silhouette: average XY scale, independent Z
    sxy = 0.5 * (sx + sy)
    obj.scale = (sxy, sxy, sz)
    apply_all(obj)
    _, _, _, min_z, _ = bbox_size_mm(obj)
    obj.location.z += mm(bottom_z_mm) - min_z
    apply_all(obj)


def create_wood_base(mats) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=mm(DIM["Wood_Base"][0] * 0.5), depth=mm(DIM["Wood_Base"][2]), location=(0, 0, mm(DIM["Wood_Base"][2] * 0.5)))
    base = bpy.context.active_object
    base.name = "Wood_Base"

    # bevel top edge slightly
    bev = base.modifiers.new("Bevel", "BEVEL")
    bev.width = mm(1.2)
    bev.segments = 3
    bpy.ops.object.modifier_apply(modifier=bev.name)

    # glass seat trench
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=mm(SEAT_OUTER * 0.5), depth=mm(4.0), location=(0, 0, mm(SEAT_Z)))
    outer_cut = bpy.context.active_object
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=mm(SEAT_INNER * 0.5), depth=mm(5.0), location=(0, 0, mm(SEAT_Z)))
    inner_keep = bpy.context.active_object
    # boolean: base - (outer_cut - inner) approximated by torus-like ring via outer then add back inner is hard;
    # use torus cutter instead
    bpy.data.objects.remove(outer_cut, do_unlink=True)
    bpy.data.objects.remove(inner_keep, do_unlink=True)

    bpy.ops.mesh.primitive_torus_add(
        major_segments=96,
        minor_segments=16,
        major_radius=mm((SEAT_INNER + SEAT_OUTER) * 0.25),
        minor_radius=mm((SEAT_OUTER - SEAT_INNER) * 0.30),
        location=(0, 0, mm(SEAT_Z)),
    )
    cutter = bpy.context.active_object
    cutter.scale = (1.0, 1.0, 0.45)
    apply_all(cutter)
    mod = base.modifiers.new("Seat", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

    # Merry Christmas engraving (text curve -> mesh boolean)
    curve = bpy.data.curves.new("EngraveText", "FONT")
    curve.body = "Merry Christmas"
    curve.size = mm(14)
    curve.extrude = mm(0.9)
    curve.bevel_depth = mm(0.15)
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    text_obj = bpy.data.objects.new("Engrave", curve)
    link(text_obj)
    text_obj.rotation_euler = (math.radians(90), 0, 0)
    text_obj.location = (0, -mm(DIM["Wood_Base"][1] * 0.42), mm(22))
    bpy.context.view_layer.objects.active = text_obj
    text_obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    text_obj = bpy.context.active_object
    mod = base.modifiers.new("EngraveBool", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = text_obj
    bpy.context.view_layer.objects.active = base
    try:
        bpy.ops.object.modifier_apply(modifier=mod.name)
    except Exception:
        base.modifiers.remove(mod)
        log("Engrave boolean skipped (topology)")
    bpy.data.objects.remove(text_obj, do_unlink=True)

    base.data.materials.clear()
    base.data.materials.append(mats["wood"])
    return base


def create_glass_cover(mats) -> bpy.types.Object:
    outer_r = mm(DIM["Glass_Cover"][0] * 0.5)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=outer_r, location=(0, 0, 0))
    glass = bpy.context.active_object
    glass.name = "Glass_Cover"
    bm = bmesh.new()
    bm.from_mesh(glass.data)
    cut_z = -outer_r * 0.06
    for v in list(bm.verts):
        if v.co.z < cut_z:
            bm.verts.remove(v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(glass.data)
    bm.free()

    solid = glass.modifiers.new("Solidify", "SOLIDIFY")
    solid.thickness = mm(GLASS_WALL)
    solid.offset = -1.0
    bpy.context.view_layer.objects.active = glass
    bpy.ops.object.modifier_apply(modifier=solid.name)

    # Match report height
    apply_all(glass)
    _, _, h, min_z, _ = bbox_size_mm(glass)
    glass.scale.z *= mm(DIM["Glass_Cover"][2]) / max(h, 1e-9)
    apply_all(glass)
    _, _, _, min_z, _ = bbox_size_mm(glass)
    glass.location.z += mm(SEAT_Z) - min_z
    apply_all(glass)
    glass.data.materials.clear()
    glass.data.materials.append(mats["glass"])
    return glass


def create_snow_insert(mats) -> bpy.types.Object:
    w, d, h = DIM["Snow_Insert"]
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=mm(w * 0.5), depth=mm(h * 0.55), location=(0, 0, 0))
    snow = bpy.context.active_object
    snow.name = "Snow_Insert"
    # domed top
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=mm(w * 0.48), location=(0, 0, mm(h * 0.15)))
    dome = bpy.context.active_object
    # cut lower half of dome
    bm = bmesh.new()
    bm.from_mesh(dome.data)
    for v in list(bm.verts):
        if v.co.z < 0:
            bm.verts.remove(v)
    bm.to_mesh(dome.data)
    bm.free()
    bpy.ops.object.select_all(action="DESELECT")
    snow.select_set(True)
    dome.select_set(True)
    bpy.context.view_layer.objects.active = snow
    snow = join_selected("Snow_Insert", mats["snow"])

    # six locating recesses (approx positions around center)
    recesses = [
        (-0.035, 0.025),  # tree left
        (0.032, 0.018),   # tree right
        (0.0, -0.005),    # bunny
        (-0.028, -0.030), # gift left
        (0.026, -0.028),  # gift right
        (0.0, -0.042),    # gift front
    ]
    for i, (x, y) in enumerate(recesses):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=mm(6.5 if i < 3 else 5.0), depth=mm(6.0), location=(x, y, mm(h * 0.25)))
        cut = bpy.context.active_object
        mod = snow.modifiers.new(f"Recess{i}", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.object = cut
        bpy.context.view_layer.objects.active = snow
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut, do_unlink=True)

    # place on base top (wood height ~44.7, snow sits near seat)
    fit_object_to_dims(snow, DIM["Snow_Insert"], bottom_z_mm=DIM["Wood_Base"][2] - 8.0)
    return snow


def create_tree(name: str, target_mm, mats, bottom_z_mm: float, loc_xy, ornament_count: int, wire_r_mm: float) -> bpy.types.Object:
    parts = []
    # trunk
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=mm(3.0), depth=mm(target_mm[2] * 0.22), location=(0, 0, mm(target_mm[2] * 0.08)))
    trunk = bpy.context.active_object
    trunk.data.materials.append(mats["trunk"])
    parts.append(trunk)
    # foliage tiers
    tiers = 5
    for i in range(tiers):
        t = i / (tiers - 1)
        r = mm(target_mm[0] * 0.48 * (1.0 - 0.55 * t))
        z = mm(target_mm[2] * (0.18 + 0.14 * i))
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r, radius2=mm(2.0), depth=mm(target_mm[2] * 0.22), location=(0, 0, z))
        cone = bpy.context.active_object
        cone.data.materials.append(mats["tree"])
        parts.append(cone)
    # star
    bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=mm(7.5), depth=mm(2.5), location=(0, 0, mm(target_mm[2] * 0.98)))
    star = bpy.context.active_object
    star.rotation_euler = (0, 0, math.radians(18))
    star.scale = (1.0, 1.0, 0.35)
    apply_all(star)
    # make more star-like by scaling via another thin cylinder cross
    bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=mm(7.5), depth=mm(2.5), location=(0, 0, mm(target_mm[2] * 0.98)))
    star2 = bpy.context.active_object
    star2.rotation_euler = (0, 0, math.radians(54))
    star2.scale = (1.0, 1.0, 0.35)
    apply_all(star2)
    bpy.ops.object.select_all(action="DESELECT")
    star.select_set(True)
    star2.select_set(True)
    bpy.context.view_layer.objects.active = star
    star = join_selected(f"{name}_Star", mats["star"])
    parts.append(star)

    # ornaments
    for i in range(ornament_count):
        ang = i * 2.399  # golden angle-ish
        tier = (i % tiers) + 0.35
        rr = mm(target_mm[0] * 0.42 * (1.0 - 0.5 * (tier / tiers)))
        z = mm(target_mm[2] * (0.22 + 0.14 * (i % tiers) + 0.04))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=mm(2.4), location=(rr * math.cos(ang), rr * math.sin(ang), z))
        o = bpy.context.active_object
        o.data.materials.append(mats["ornament"])
        parts.append(o)

    # spiral garland (curve)
    curve_data = bpy.data.curves.new(f"{name}_Garland", "CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = mm(wire_r_mm)
    curve_data.bevel_resolution = 3
    spline = curve_data.splines.new("NURBS")
    turns = 3.5
    n = 64
    spline.points.add(n - 1)
    for i in range(n):
        t = i / (n - 1)
        ang = t * turns * 2 * math.pi
        rr = mm(target_mm[0] * 0.40 * (1.0 - 0.45 * t))
        z = mm(target_mm[2] * (0.20 + 0.70 * t))
        spline.points[i].co = (rr * math.cos(ang), rr * math.sin(ang), z, 1)
    gobj = bpy.data.objects.new(f"{name}_Garland", curve_data)
    link(gobj, mats["garland"])
    bpy.context.view_layer.objects.active = gobj
    gobj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    gobj = bpy.context.active_object
    parts.append(gobj)

    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    tree = join_selected(name, None)
    # keep multi-materials
    fit_object_to_dims(tree, target_mm, bottom_z_mm)
    tree.location.x = loc_xy[0]
    tree.location.y = loc_xy[1]
    apply_all(tree)
    return tree


def create_bunny(mats, bottom_z_mm: float, loc_xy) -> bpy.types.Object:
    parts = []
    # body
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=mm(16), location=(0, 0, mm(18)))
    body = bpy.context.active_object
    body.scale = (1.0, 0.85, 1.15)
    apply_all(body)
    parts.append(body)
    # head
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=mm(11), location=(0, mm(2), mm(40)))
    head = bpy.context.active_object
    parts.append(head)
    # ears
    for x in (-mm(5), mm(5)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=mm(3.2), depth=mm(22), location=(x, mm(-1), mm(55)))
        ear = bpy.context.active_object
        ear.scale = (0.7, 0.45, 1.0)
        apply_all(ear)
        parts.append(ear)
    # snout
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=mm(4.5), location=(0, mm(10), mm(38)))
    parts.append(bpy.context.active_object)
    # scarf
    bpy.ops.mesh.primitive_torus_add(major_segments=32, minor_segments=12, major_radius=mm(10), minor_radius=mm(2.2), location=(0, 0, mm(30)))
    scarf = bpy.context.active_object
    scarf.rotation_euler = (math.radians(12), 0, 0)
    apply_all(scarf)
    scarf.data.materials.append(mats["scarf"])
    parts.append(scarf)
    # scarf tail
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(mm(8), mm(6), mm(24)))
    tail = bpy.context.active_object
    tail.scale = (mm(4), mm(10), mm(2.5))
    apply_all(tail)
    tail.data.materials.append(mats["scarf"])
    parts.append(tail)
    # hat
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=mm(10), radius2=mm(2), depth=mm(18), location=(0, mm(-1), mm(52)))
    hat = bpy.context.active_object
    hat.rotation_euler = (math.radians(-18), 0, math.radians(12))
    apply_all(hat)
    hat.data.materials.append(mats["hat"])
    parts.append(hat)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=mm(3.5), location=(mm(-1), mm(-6), mm(61)))
    pom = bpy.context.active_object
    pom.data.materials.append(mats["snow"])
    parts.append(pom)
    # feet
    for x in (-mm(7), mm(7)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=mm(5), location=(x, mm(4), mm(5)))
        parts.append(bpy.context.active_object)

    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        if not p.data.materials:
            p.data.materials.append(mats["bunny"])
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bunny = join_selected("Bunny", None)
    fit_object_to_dims(bunny, DIM["Bunny"], bottom_z_mm)
    bunny.location.x = loc_xy[0]
    bunny.location.y = loc_xy[1]
    apply_all(bunny)
    return bunny


def create_gift(name: str, target_mm, mats, bottom_z_mm: float, loc_xy) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, mm(target_mm[2] * 0.5)))
    box = bpy.context.active_object
    box.scale = (mm(target_mm[0]), mm(target_mm[1]), mm(target_mm[2]))
    apply_all(box)
    box.data.materials.append(mats["gift"])

    # ribbon cross
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, mm(target_mm[2] * 0.52)))
    r1 = bpy.context.active_object
    r1.scale = (mm(target_mm[0] * 1.02), mm(3.2), mm(target_mm[2] * 1.02))
    apply_all(r1)
    r1.data.materials.append(mats["ribbon"])
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, mm(target_mm[2] * 0.52)))
    r2 = bpy.context.active_object
    r2.scale = (mm(3.2), mm(target_mm[1] * 1.02), mm(target_mm[2] * 1.02))
    apply_all(r2)
    r2.data.materials.append(mats["ribbon"])

    # bow loops
    bpy.ops.mesh.primitive_torus_add(major_segments=24, minor_segments=10, major_radius=mm(5.5), minor_radius=mm(1.6), location=(-mm(5), 0, mm(target_mm[2] + 2)))
    b1 = bpy.context.active_object
    b1.rotation_euler = (math.radians(90), 0, math.radians(25))
    apply_all(b1)
    b1.data.materials.append(mats["ribbon"])
    bpy.ops.mesh.primitive_torus_add(major_segments=24, minor_segments=10, major_radius=mm(5.5), minor_radius=mm(1.6), location=(mm(5), 0, mm(target_mm[2] + 2)))
    b2 = bpy.context.active_object
    b2.rotation_euler = (math.radians(90), 0, math.radians(-25))
    apply_all(b2)
    b2.data.materials.append(mats["ribbon"])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=mm(2.2), location=(0, 0, mm(target_mm[2] + 2)))
    knot = bpy.context.active_object
    knot.data.materials.append(mats["ribbon"])

    bpy.ops.object.select_all(action="DESELECT")
    for o in (box, r1, r2, b1, b2, knot):
        o.select_set(True)
    bpy.context.view_layer.objects.active = box
    gift = join_selected(name, None)
    fit_object_to_dims(gift, target_mm, bottom_z_mm)
    gift.location.x = loc_xy[0]
    gift.location.y = loc_xy[1]
    apply_all(gift)
    return gift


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


def combined_bbox_mm(objs):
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
    size = combined_bbox_mm(objs)
    center = Vector((0, 0, mm(size[2] * 0.45)))
    dist = max(mm(max(size[0], size[1]) * 1.25), 0.38)
    views = {
        "oblique": center + Vector((dist * 0.75, -dist * 0.95, dist * 0.4)),
        "front": center + Vector((0, -dist, 0.02)),
        "right": center + Vector((dist, 0, 0.02)),
        "top": center + Vector((0, 0, dist * 1.15)),
        "back": center + Vector((0, dist, 0.02)),
    }
    SHOT.mkdir(parents=True, exist_ok=True)
    for name, loc in views.items():
        look_at(cam, center, loc)
        path = SHOT / f"exp06_complete_{name}.png"
        bpy.context.scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        log(f"Wrote {path.name}")


def export_obj(objs) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        if o.type == "MESH":
            o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.obj_export(
        filepath=str(OUT_OBJ),
        export_selected_objects=True,
        forward_axis="NEGATIVE_Z",
        up_axis="Y",
        export_materials=True,
    )


def main() -> int:
    try:
        reset_scene()
        setup_world()
        mats = {
            "wood": mat("Wood", (0.40, 0.22, 0.10), 0.55),
            "glass": mat("Glass", (0.92, 0.96, 1.0), 0.03, trans=1.0, ior=1.45),
            "snow": mat("Snow", (0.93, 0.95, 0.97), 0.72),
            "tree": mat("Tree", (0.12, 0.38, 0.16), 0.55),
            "trunk": mat("Trunk", (0.28, 0.16, 0.08), 0.7),
            "star": mat("Star", (0.95, 0.80, 0.15), 0.25, metal=0.35),
            "ornament": mat("Ornament", (0.75, 0.12, 0.12), 0.25, metal=0.2),
            "garland": mat("Garland", (0.85, 0.75, 0.20), 0.35, metal=0.4),
            "bunny": mat("Bunny", (0.94, 0.94, 0.92), 0.65),
            "scarf": mat("Scarf", (0.70, 0.08, 0.10), 0.5),
            "hat": mat("Hat", (0.65, 0.05, 0.08), 0.45),
            "gift": mat("Gift", (0.15, 0.35, 0.65), 0.4),
            "ribbon": mat("Ribbon", (0.75, 0.12, 0.18), 0.35),
        }

        snow_top = DIM["Wood_Base"][2] - 8.0 + DIM["Snow_Insert"][2]
        # approximate seating of ornaments on snow top
        ornament_z = snow_top - 2.0

        base = create_wood_base(mats)
        snow = create_snow_insert(mats)
        tree_l = create_tree("Tree_Left", DIM["Tree_Left"], mats, ornament_z, (-mm(35), mm(22)), ornament_count=28, wire_r_mm=0.6)
        tree_r = create_tree("Tree_Right", DIM["Tree_Right"], mats, ornament_z, (mm(32), mm(16)), ornament_count=22, wire_r_mm=0.6)
        bunny = create_bunny(mats, ornament_z, (0.0, mm(-2)))
        gift_l = create_gift("Gift_Left", DIM["Gift_Left"], mats, ornament_z, (-mm(28), -mm(32)))
        gift_r = create_gift("Gift_Right", DIM["Gift_Right"], mats, ornament_z, (mm(26), -mm(30)))
        gift_f = create_gift("Gift_Front", DIM["Gift_Front"], mats, ornament_z, (0.0, -mm(45)))
        # recolor gifts a bit differently
        if gift_r.data.materials:
            gift_r.data.materials[0] = mat("GiftR", (0.15, 0.55, 0.28), 0.4)
        if gift_f.data.materials:
            gift_f.data.materials[0] = mat("GiftF", (0.55, 0.20, 0.55), 0.4)

        glass = create_glass_cover(mats)

        objs = [base, snow, tree_l, tree_r, bunny, gift_l, gift_r, gift_f, glass]
        st = mesh_stats(objs)
        size = combined_bbox_mm(objs)
        render_views(objs)
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
        export_obj(objs)

        payload = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "method": "Pure GPT/Agent + Blender Python procedural (NOT image-to-3D)",
            "not_pure_image_to_3d": True,
            "parts": list(DIM.keys()),
            "detail_features": [
                "glass solidify wall",
                "wood seat groove",
                "Merry Christmas engraving attempt",
                "snow dome + 6 recesses",
                "tree tiers + star + ornaments + spiral garland",
                "bunny ears/hat/scarf/pom",
                "gift ribbon + bow loops",
            ],
            "bbox_mm": list(size),
            **st,
            "outputs": {"blend": str(OUT_BLEND), "obj": str(OUT_OBJ)},
        }
        NOTES.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        RUN.write_text(
            f"""# EXP06 GPT + Blender Python — run log

- Status: **Complete 9-part procedural snow globe exported**
- Method: Pure GPT/Agent + Blender Python (**not** image-to-3D; **not** Hunyuan hybrid)
- Parts: {', '.join(st['object_names'])}
- Triangles: {st['triangle_count']}
- BBox mm: {size[0]:.2f} × {size[1]:.2f} × {size[2]:.2f}
- Detail: tree ornaments/garland/star, bunny hat/scarf, gift bows, snow recesses, glass wall, base engraving
- Outputs:
  - `{OUT_BLEND.name}`
  - `{OUT_OBJ.name}`
  - `screenshots/exp06_complete_*.png`
- Cost: 0
- Comparison note: evaluate for dimensional control + separability + glass engineering, not photographic texture fidelity vs Meshy/Hunyuan.
""",
            encoding="utf-8",
        )
        log(f"Done tris={st['triangle_count']} bbox_mm={size}")
        return 0
    except Exception:
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
