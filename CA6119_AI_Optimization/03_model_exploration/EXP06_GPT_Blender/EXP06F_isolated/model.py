import bpy
import math
import random
import numpy as np
from math import sin, cos, pi, sqrt, exp, atan2, radians
from mathutils import Vector

random.seed(241225)
TAU = 2.0 * pi

# ------------------------------------------------------------
# Scene and mesh utilities
# ------------------------------------------------------------

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.unit_settings.system = 'NONE'

def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

BASE = collection("01 | Carved walnut pedestal")
SNOW = collection("02 | Snow landscape")
LEFT = collection("03 | Tall Christmas tree")
RIGHT = collection("04 | Small Christmas tree")
BUNNY = collection("05 | Snow rabbit")
GIFTS = collection("06 | Wrapped presents")
GLASS = collection("07 | Glass globe")

def mesh_object(name, verts, faces, mat, coll, smooth=True):
    me = bpy.data.meshes.new(name + " Mesh")
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if mat:
        me.materials.append(mat)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return ob

def loft(name, rings, mat, coll, caps=True, cyclic=False, reverse=False):
    verts = []
    ids = []
    for ring in rings:
        ids.append(list(range(len(verts), len(verts) + len(ring))))
        verts.extend([tuple(p) for p in ring])
    faces = []
    count = len(rings) if cyclic else len(rings) - 1
    for k in range(count):
        a = ids[k]
        b = ids[(k + 1) % len(ids)]
        if len(a) == 1:
            for j in range(len(b)):
                faces.append((a[0], b[(j + 1) % len(b)], b[j]))
        elif len(b) == 1:
            for j in range(len(a)):
                faces.append((a[j], a[(j + 1) % len(a)], b[0]))
        else:
            n = len(a)
            for j in range(n):
                q = (j + 1) % n
                faces.append((a[j], a[q], b[q], b[j]))
    if caps and not cyclic:
        if len(ids[0]) > 2:
            faces.append(tuple(reversed(ids[0])))
        if len(ids[-1]) > 2:
            faces.append(tuple(ids[-1]))
    if reverse:
        faces = [tuple(reversed(f)) for f in faces]
    return mesh_object(name, verts, faces, mat, coll)

def lathe(name, profile, mat, coll, center=(0, 0, 0), segments=96):
    cx, cy, cz = center
    rings = []
    for r, z in profile:
        if abs(r) < 1e-8:
            rings.append([(cx, cy, cz + z)])
        else:
            rings.append([
                (cx + r * cos(TAU * j / segments),
                 cy + r * sin(TAU * j / segments), cz + z)
                for j in range(segments)
            ])
    return loft(name, rings, mat, coll)

def signedpow(x, p):
    return math.copysign(abs(x) ** p, x)

def ellipsoid(name, loc, radii, mat, coll, rotation=(0, 0, 0),
              segments=48, steps=28, exponent=1.0, taper=0.0):
    rx, ry, rz = radii
    rings = []
    for i in range(steps + 1):
        t = -pi / 2 + pi * i / steps
        v = signedpow(sin(t), exponent)
        rr = max(0.0, cos(t)) ** exponent * (1.0 - taper * v)
        if i == 0 or i == steps:
            rings.append([(0, 0, rz * v)])
        else:
            rings.append([
                (rx * rr * cos(TAU * j / segments),
                 ry * rr * sin(TAU * j / segments),
                 rz * v)
                for j in range(segments)
            ])
    ob = loft(name, rings, mat, coll)
    ob.location = loc
    ob.rotation_euler = rotation
    return ob

def sphere(name, loc, r, mat, coll, segments=28, steps=16):
    return ellipsoid(name, loc, (r, r, r), mat, coll,
                     segments=segments, steps=steps)

def catmull(points, steps=8, closed=False):
    p = [np.array(v, dtype=float) for v in points]
    out = []
    length = len(p)
    count = length if closed else length - 1
    for i in range(count):
        a = p[(i - 1) % length] if closed else p[max(0, i - 1)]
        b = p[i]
        c = p[(i + 1) % length]
        d = p[(i + 2) % length] if closed else p[min(length - 1, i + 2)]
        for j in range(steps):
            t = j / steps
            q = 0.5 * ((2 * b) + (-a + c) * t +
                       (2 * a - 5 * b + 4 * c - d) * t * t +
                       (-a + 3 * b - 3 * c + d) * t * t * t)
            out.append(tuple(q))
    if not closed:
        out.append(tuple(p[-1]))
    return out

def tangent_at(points, i, closed=False):
    if closed:
        a = points[(i - 1) % len(points)]
        b = points[(i + 1) % len(points)]
    else:
        a = points[max(i - 1, 0)]
        b = points[min(i + 1, len(points) - 1)]
    return (Vector(b) - Vector(a)).normalized()

def tube(name, path, radius, mat, coll, sides=12, closed=False):
    points = [Vector(p) for p in path]
    rings = []
    prev = None
    for i, p in enumerate(points):
        t = tangent_at(points, i, closed)
        if prev is None:
            axis = Vector((0, 0, 1))
            if abs(t.dot(axis)) > 0.92:
                axis = Vector((1, 0, 0))
            u = t.cross(axis).normalized()
        else:
            u = prev - t * prev.dot(t)
            if u.length < 0.00001:
                u = t.cross(Vector((0, 1, 0)))
            u.normalize()
        v = t.cross(u).normalized()
        prev = u
        r = radius[i] if isinstance(radius, (tuple, list, np.ndarray)) else radius
        rings.append([p + r * (cos(TAU * j / sides) * u +
                               sin(TAU * j / sides) * v)
                      for j in range(sides)])
    return loft(name, rings, mat, coll, cyclic=closed)

def rounded_rect_section(hw, hh, radius, steps=4):
    radius = min(hw, hh, radius)
    out = []
    for a, x, y in [
        (0, hw - radius, hh - radius),
        (pi / 2, -hw + radius, hh - radius),
        (pi, -hw + radius, -hh + radius),
        (3 * pi / 2, hw - radius, -hh + radius)
    ]:
        for j in range(steps + 1):
            t = a + pi / 2 * j / steps
            out.append((x + radius * cos(t), y + radius * sin(t)))
    return out

def ribbon(name, path, width, thickness, width_axis, mat, coll,
           steps=8, bevel=None, taper=None):
    pts = [Vector(p) for p in catmull(path, steps)]
    rings = []
    for i, p in enumerate(pts):
        t = tangent_at(pts, i)
        if callable(width_axis):
            u = Vector(width_axis(i / (len(pts) - 1)))
        else:
            u = Vector(width_axis)
        u -= t * u.dot(t)
        if u.length < 1e-5:
            u = t.cross(Vector((0, 0, 1)))
        u.normalize()
        v = t.cross(u).normalized()
        factor = taper(i / (len(pts) - 1)) if taper else 1.0
        hw = width * factor * 0.5
        hh = thickness * 0.5
        br = bevel if bevel is not None else hh * 0.78
        sec = rounded_rect_section(hw, hh, br, 3)
        rings.append([p + x * u + y * v for x, y in sec])
    return loft(name, rings, mat, coll)

def rounded_box(name, loc, size, bevel, mat, coll, rotation=0.0):
    x, y, z = (s * 0.5 for s in size)
    verts = [
        (-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
        (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)
    ]
    faces = [
        (3, 2, 1, 0), (4, 5, 6, 7),
        (0, 1, 5, 4), (1, 2, 6, 5),
        (2, 3, 7, 6), (3, 0, 4, 7)
    ]
    ob = mesh_object(name, verts, faces, mat, coll, smooth=False)
    ob.location = loc
    ob.rotation_euler.z = rotation
    mod = ob.modifiers.new("Rounded edges", 'BEVEL')
    mod.width = min(bevel, x * 0.95, y * 0.95, z * 0.95)
    mod.segments = 5
    mod.limit_method = 'NONE'
    mod.harden_normals = True
    normal = ob.modifiers.new("Weighted normals", 'WEIGHTED_NORMAL')
    normal.keep_sharp = True
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = ob.evaluated_get(depsgraph)
    newmesh = bpy.data.meshes.new_from_object(evaluated, depsgraph=depsgraph)
    oldmesh = ob.data
    ob.modifiers.clear()
    ob.data = newmesh
    bpy.data.meshes.remove(oldmesh)
    return ob

# ------------------------------------------------------------
# Materials
# ------------------------------------------------------------

def srgb(hexcode):
    s = hexcode.lstrip("#")
    rgb = [int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
                 for v in rgb) + (1.0,)

def new_mat(name, color, roughness=0.5, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = srgb(color)
    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = srgb(color)
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Metallic"].default_value = metallic
    return mat

def node(nt, kind, x=0, y=0):
    n = nt.nodes.new(kind)
    n.location = (x, y)
    return n

def wire(nt, a, b):
    nt.links.new(a, b)

def assign(nt, value, socket):
    if hasattr(value, "is_output"):
        wire(nt, value, socket)
    else:
        socket.default_value = value

def mathnode(nt, op, a, b=None, x=0, y=0):
    n = node(nt, 'ShaderNodeMath', x, y)
    n.operation = op
    assign(nt, a, n.inputs[0])
    if b is not None:
        assign(nt, b, n.inputs[1])
    return n.outputs[0]

def vecmath(nt, op, a, b, x=0, y=0):
    n = node(nt, 'ShaderNodeVectorMath', x, y)
    n.operation = op
    assign(nt, a, n.inputs[0])
    assign(nt, b, n.inputs[1])
    return n.outputs[0]

def mixcolor(nt, fac, a, b, x=0, y=0):
    n = node(nt, 'ShaderNodeMixRGB', x, y)
    n.blend_type = 'MIX'
    assign(nt, fac, n.inputs[0])
    assign(nt, a, n.inputs[1])
    assign(nt, b, n.inputs[2])
    return n.outputs[0]

def ramp(nt, inp, stops, x=0, y=0):
    n = node(nt, 'ShaderNodeValToRGB', x, y)
    cr = n.color_ramp
    cr.interpolation = 'EASE'
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = srgb(stops[0][1])
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = srgb(stops[-1][1])
    for pos, col in stops[1:-1]:
        e = cr.elements.new(pos)
        e.color = srgb(col)
    wire(nt, inp, n.inputs[0])
    return n.outputs[0]

def noise_node(nt, vector, scale, detail, roughness, distortion=0.0, x=0, y=0):
    n = node(nt, 'ShaderNodeTexNoise', x, y)
    n.noise_dimensions = '3D'
    wire(nt, vector, n.inputs["Vector"])
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = roughness
    n.inputs["Distortion"].default_value = distortion
    return n

def add_bump(mat, scale=120, strength=0.12, distance=0.008):
    nt = mat.node_tree
    bs = nt.nodes.get("Principled BSDF")
    tc = node(nt, 'ShaderNodeTexCoord', -780, -310)
    noise = noise_node(nt, tc.outputs["Object"], scale, 2.2, 0.66, 0.0, -540, -310)
    bump = node(nt, 'ShaderNodeBump', -220, -240)
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    wire(nt, noise.outputs["Fac"], bump.inputs["Height"])
    wire(nt, bump.outputs["Normal"], bs.inputs["Normal"])

def soft_mat(name, color, roughness, bump_scale=140, strength=0.1):
    m = new_mat(name, color, roughness)
    bs = m.node_tree.nodes.get("Principled BSDF")
    if bs.inputs.get("Sheen Weight"):
        bs.inputs["Sheen Weight"].default_value = 0.095
    add_bump(m, bump_scale, strength, 0.009)
    return m

snow_mat = soft_mat("Fresh ivory snow | fine crystals", "#F2EDEA", 0.82, 145, 0.19)
rabbit_white = soft_mat("Snow rabbit | white felt", "#F8F3EF", 0.76, 180, 0.13)
pom_white = soft_mat("Hat trim | soft white wool", "#FFF9F3", 0.79, 130, 0.19)
red_cloth = soft_mat("Christmas red | wool", "#C84446", 0.64, 170, 0.095)
scarf_shadow = soft_mat("Scarf | deep folds", "#B6373A", 0.66, 170, 0.1)
eye_mat = new_mat("Chocolate brown eyes", "#50382C", 0.36)
nose_mat = soft_mat("Small carrot nose", "#EB7939", 0.53, 160, 0.04)

green_mats = [
    soft_mat("Pine | fresh upper needles", "#54884B", 0.68, 135, 0.045),
    soft_mat("Pine | spring green", "#528348", 0.68, 135, 0.045),
    soft_mat("Pine | soft mid green", "#4F8047", 0.68, 135, 0.045),
    soft_mat("Pine | forest green", "#4C7C44", 0.69, 135, 0.045),
    soft_mat("Pine | deep lower green", "#487740", 0.69, 135, 0.045),
    soft_mat("Pine | moss green", "#466F3C", 0.69, 135, 0.045)
]
green_core = soft_mat("Pine | shaded branch undersides", "#3D6436", 0.76, 130, 0.04)
trunk_mat = new_mat("Tree trunks | cinnamon brown", "#795036", 0.68)
gold = new_mat("Ornaments | warm polished gold", "#E8AC49", 0.245, 0.73)
star_gold = new_mat("Stars | satin gold", "#F2B958", 0.31, 0.62)
garland_gold = new_mat("Garlands | spun gold", "#E7AC4C", 0.265, 0.70)
cream_satin = new_mat("Ribbon | champagne satin", "#F3D397", 0.37, 0.16)
red_satin = new_mat("Ribbon | cranberry satin", "#C84B4B", 0.4, 0.1)
for m in (cream_satin, red_satin):
    bs = m.node_tree.nodes.get("Principled BSDF")
    if bs.inputs.get("Sheen Weight"):
        bs.inputs["Sheen Weight"].default_value = 0.22
    add_bump(m, 210, 0.045, 0.003)

def make_wood():
    mat = new_mat("Walnut | flowing grain and recessed inscription", "#80442D", 0.48)
    nt = mat.node_tree
    bs = nt.nodes.get("Principled BSDF")
    tc = node(nt, 'ShaderNodeTexCoord', -1500, 120)
    co = tc.outputs["Object"]

    coarse_coords = vecmath(nt, 'MULTIPLY', co, (0.72, 0.72, 1.7), -1320, 340)
    coarse = noise_node(nt, coarse_coords, 1.15, 3.5, 0.58, 0.32, -1130, 350)
    fine_warp = noise_node(nt, co, 3.6, 3.0, 0.57, 0.1, -1130, 20)

    warp1 = mathnode(nt, 'MULTIPLY', coarse.outputs["Fac"], 2.6, -930, 310)
    warp2 = mathnode(nt, 'MULTIPLY', fine_warp.outputs["Fac"], 0.34, -930, 120)
    warp = mathnode(nt, 'ADD', warp1, warp2, -770, 260)
    comb = node(nt, 'ShaderNodeCombineXYZ', -600, 260)
    wire(nt, warp, comb.inputs["Z"])

    stretched = vecmath(nt, 'MULTIPLY', co, (0.77, 0.77, 11.0), -1070, -180)
    grain_co = vecmath(nt, 'ADD', stretched, comb.outputs[0], -420, 160)
    grain = noise_node(nt, grain_co, 3.7, 4.6, 0.63, 0.55, -210, 220)
    fibers_co = vecmath(nt, 'MULTIPLY', grain_co, (1.3, 1.3, 2.95), -380, -210)
    fibers = noise_node(nt, fibers_co, 5.8, 2.5, 0.65, 0.23, -180, -210)

    g1 = mathnode(nt, 'MULTIPLY', grain.outputs["Fac"], 0.70, 30, 310)
    g2 = mathnode(nt, 'MULTIPLY', fibers.outputs["Fac"], 0.30, 30, 150)
    g = mathnode(nt, 'ADD', g1, g2, 190, 240)
    colors = ramp(nt, g, [
        (0.22, "#351B16"),
        (0.345, "#51281E"),
        (0.425, "#6B3526"),
        (0.505, "#80422D"),
        (0.575, "#965036"),
        (0.66, "#A96242"),
        (0.79, "#BD7852")
    ], 370, 260)

    attr = node(nt, 'ShaderNodeAttribute', 380, -20)
    attr.attribute_name = "Carving"
    dark = mixcolor(nt, attr.outputs["Fac"], colors, srgb("#30140D"), 650, 220)
    wire(nt, dark, bs.inputs["Base Color"])

    bump = node(nt, 'ShaderNodeBump', 600, -180)
    bump.inputs["Strength"].default_value = 0.21
    bump.inputs["Distance"].default_value = 0.012
    wire(nt, g, bump.inputs["Height"])
    wire(nt, bump.outputs["Normal"], bs.inputs["Normal"])
    bs.location = (890, 140)
    nt.nodes.get("Material Output").location = (1170, 140)
    if bs.inputs.get("Coat Weight"):
        bs.inputs["Coat Weight"].default_value = 0.12
        bs.inputs["Coat Roughness"].default_value = 0.42
    return mat

wood_mat = make_wood()

# ------------------------------------------------------------
# Hand-drawn cursive inscription
# ------------------------------------------------------------

# Each control point contains horizontal position, vertical position
# and local engraving half-width in the inscription plane.

strokes = [
    # M
    [(356,1136,2.2),(362,1121,3.6),(375,1100,3.7),(393,1078,3.0),
     (407,1064,2.5),(410,1064,2.1),(405,1076,2.4),(395,1094,3.4),
     (386,1112,3.3),(387,1115,1.8),(395,1105,1.7),(408,1089,1.8),
     (425,1071,2.3),(435,1064,2.4),(431,1074,2.6),(420,1092,3.5),
     (407,1115,3.8),(401,1133,3.5),(402,1138,2.1)],
    [(367,1117,1.15),(379,1113,1.2),(390,1107,1.15)],
    # e
    [(414,1127,1.4),(426,1123,1.5),(435,1115,1.7),(437,1109,2.0),
     (433,1107,2.0),(424,1113,2.9),(418,1124,3.0),(419,1131,2.7),
     (426,1134,2.2),(436,1130,1.5),(447,1121,1.3)],
    # r
    [(443,1138,2.1),(450,1125,3.0),(459,1111,2.7),(462,1110,1.5),
     (456,1122,1.5),(466,1114,1.4),(475,1110,2.4),(477,1112,2.4),
     (471,1118,2.1),(468,1122,1.4),(474,1122,1.3),(482,1117,1.25)],
    # r
    [(477,1141,2.1),(484,1127,3.0),(493,1113,2.6),(497,1112,1.5),
     (490,1125,1.45),(501,1116,1.5),(508,1113,2.4),(510,1114,2.3),
     (504,1120,2.0),(501,1124,1.4),(507,1125,1.3),(515,1119,1.2)],
    # y
    [(529,1116,2.1),(520,1126,2.9),(515,1136,2.9),(516,1140,2.3),
     (523,1139,1.8),(533,1129,1.6),(545,1116,2.0),(542,1124,2.9),
     (530,1145,3.0),(520,1163,2.9),(511,1173,2.4),(504,1175,2.0),
     (500,1170,2.1),(503,1163,2.2),(512,1155,1.7),(527,1146,1.3),
     (541,1137,1.3),(550,1128,1.2)],
    # C
    [(617,1106,1.9),(625,1100,2.6),(632,1089,2.7),(634,1080,2.4),
     (630,1076,2.0),(621,1078,2.1),(609,1087,2.8),(596,1102,3.5),
     (587,1119,3.8),(584,1135,3.8),(587,1146,3.1),(595,1150,2.6),
     (606,1148,2.2),(616,1140,1.8),(624,1129,1.6)],
    # h
    [(621,1147,2.4),(631,1128,3.2),(644,1104,3.1),(655,1085,2.5),
     (659,1081,1.8),(654,1093,1.6),(643,1112,1.6),(632,1132,1.7),
     (644,1121,1.7),(653,1116,2.4),(657,1118,2.3),(652,1128,2.9),
     (646,1139,2.8),(646,1143,1.9),(653,1140,1.5),(664,1128,1.3)],
    # r
    [(661,1144,2.3),(669,1129,3.0),(678,1116,2.5),(681,1115,1.5),
     (675,1127,1.5),(685,1118,1.7),(692,1115,2.4),(694,1117,2.0),
     (687,1124,2.1),(685,1128,1.2),(692,1127,1.15),(702,1120,1.25)],
    # i
    [(708,1115,2.4),(701,1127,3.0),(696,1138,2.9),(697,1143,2.1),
     (704,1139,1.5),(714,1128,1.3)],
    [(715,1101,2.1),(718,1096,2.7),(720,1094,1.8)],
    # s
    [(715,1128,1.3),(725,1116,1.7),(735,1111,2.4),(740,1114,2.2),
     (735,1120,1.6),(728,1122,1.5),(727,1126,2.0),(733,1132,2.6),
     (733,1139,2.5),(728,1144,2.3),(719,1144,2.2),(714,1140,2.1),
     (715,1134,1.7),(719,1132,1.4),(722,1136,1.3)],
    # t
    [(745,1138,2.0),(747,1128,3.0),(754,1112,3.3),(762,1097,2.8),
     (767,1089,2.1),(764,1097,1.7),(755,1116,1.6),(748,1134,2.4),
     (750,1140,2.0),(757,1139,1.4),(767,1126,1.3)],
    [(744,1106,1.3),(754,1104,1.6),(767,1101,1.5),(774,1100,1.15)],
    # m
    [(763,1140,2.0),(770,1125,2.8),(778,1112,2.6),(780,1112,1.4),
     (774,1126,1.3),(786,1114,1.8),(792,1111,2.4),(793,1115,2.3),
     (787,1127,2.8),(783,1137,2.1),(789,1129,1.3),(799,1117,1.5),
     (805,1112,2.2),(806,1115,2.2),(800,1128,2.8),(798,1136,2.3),
     (803,1136,1.5),(811,1127,1.3)],
    # a
    [(828,1106,1.9),(823,1105,2.1),(815,1111,2.8),(809,1122,3.0),
     (809,1131,2.7),(813,1135,2.1),(820,1130,1.7),(827,1117,1.8),
     (831,1107,2.4),(826,1119,2.7),(823,1130,2.5),(826,1134,1.8),
     (833,1129,1.3),(840,1119,1.2)],
    # s
    [(839,1119,1.3),(846,1106,1.7),(854,1100,2.4),(860,1101,2.2),
     (859,1107,2.0),(853,1110,1.6),(847,1112,1.7),(847,1116,2.2),
     (852,1121,2.7),(852,1128,2.5),(846,1134,2.3),(838,1135,2.2),
     (833,1131,2.1),(834,1125,1.7),(838,1124,1.4),(840,1128,1.3)]
]

def inscription_field():
    scale = 3
    xmin, ymin = 338, 1042
    w, h = 540 * scale, 150 * scale
    field = np.full((h, w), 20.0, dtype=np.float32)
    for stroke in strokes:
        line = catmull(stroke, 12)
        for p, q in zip(line[:-1], line[1:]):
            x1, y1, r1 = p
            x2, y2, r2 = q
            margin = max(r1, r2) + 2.5
            i0 = max(0, int((min(x1, x2) - margin - xmin) * scale))
            i1 = min(w, int((max(x1, x2) + margin - xmin) * scale) + 2)
            j0 = max(0, int((min(y1, y2) - margin - ymin) * scale))
            j1 = min(h, int((max(y1, y2) + margin - ymin) * scale) + 2)
            if i1 <= i0 or j1 <= j0:
                continue
            xx = np.arange(i0, i1, dtype=np.float32)[None, :] / scale + xmin
            yy = np.arange(j0, j1, dtype=np.float32)[:, None] / scale + ymin
            dx, dy = x2 - x1, y2 - y1
            f = np.clip(((xx - x1) * dx + (yy - y1) * dy) /
                        (dx * dx + dy * dy + 1e-9), 0.0, 1.0)
            dist = np.sqrt((xx - x1 - dx * f) ** 2 +
                           (yy - y1 - dy * f) ** 2) - (r1 + (r2 - r1) * f)
            patch = field[j0:j1, i0:i1]
            np.minimum(patch, dist, out=patch)
    return field, scale, xmin, ymin

def make_pedestal():
    field, scale, xmin, ymin = inscription_field()

    angles = np.concatenate((
        np.linspace(-pi, -0.56, 125, endpoint=False),
        np.linspace(-0.56, 0.56, 1120, endpoint=False),
        np.linspace(0.56, pi, 125, endpoint=False)
    ))
    n = len(angles)
    sa = np.sin(angles)
    ca = np.cos(angles)

    profile = [
        (0.045, 4.50),
        (0.015, 4.83),
        (0.002, 5.03),
        (0.008, 5.18),
        (0.026, 5.29),
        (0.061, 5.39),
        (0.110, 5.470),
        (0.171, 5.535),
        (0.231, 5.575),
        (0.290, 5.597),
        (0.345, 5.607)
    ]

    def outer_radius(z):
        dz = z - 0.435
        return 5.610 - 0.218 * dz * dz - 0.031 * dz ** 4

    for z in np.linspace(0.37, 1.68, 266):
        profile.append((float(z), outer_radius(float(z))))
    for z in np.linspace(1.70, 1.86, 12):
        profile.append((float(z), outer_radius(float(z))))
    profile.extend([
        (1.884, 5.034),
        (1.910, 5.005),
        (1.934, 4.975),
        (1.954, 4.949),
        (1.969, 4.924),
        (1.976, 4.901),
        (1.971, 4.880),
        (1.958, 4.861),
        (1.936, 4.850),
        (1.895, 4.846),
        (1.830, 4.844),
        (1.745, 4.838),
        (1.708, 4.816),
        (1.690, 4.780),
        (1.687, 4.53),
        (1.687, 3.90)
    ])

    verts = []
    carving = []
    for z, radius in profile:
        r = np.full(n, radius, dtype=np.float64)
        shade = np.zeros(n, dtype=np.float32)
        if 0.36 <= z <= 1.685:
            px = 627.0 + 100.0 * radius * sa
            py = 1062.0 - 96.1 * z + 27.7 * radius * ca
            u = (px - xmin) * scale
            v = (py - ymin) * scale
            valid = ((u >= 0) & (u < field.shape[1] - 1) &
                     (v >= 0) & (v < field.shape[0] - 1) & (ca > 0.0))
            ui = np.clip(u.astype(np.int32), 0, field.shape[1] - 2)
            vi = np.clip(v.astype(np.int32), 0, field.shape[0] - 2)
            fu = u - ui
            fv = v - vi
            dist = ((1 - fu) * (1 - fv) * field[vi, ui] +
                    fu * (1 - fv) * field[vi, ui + 1] +
                    (1 - fu) * fv * field[vi + 1, ui] +
                    fu * fv * field[vi + 1, ui + 1])
            dist = np.where(valid, dist, 20.0)
            amount = np.clip((0.65 - dist) / 3.20, 0.0, 1.0)
            amount = amount * amount * (3 - 2 * amount)
            edge = np.exp(-((dist - 0.47) / 0.62) ** 2)
            r -= 0.039 * amount
            r += 0.0019 * edge
            shade = (0.78 * amount ** 0.66).astype(np.float32)

        verts.extend(zip((r * sa).tolist(), (-r * ca).tolist(), [z] * n))
        carving.extend(shade.tolist())

    faces = []
    for i in range(len(profile) - 1):
        a = i * n
        b = (i + 1) * n
        for j in range(n):
            k = (j + 1) % n
            faces.append((a + j, a + k, b + k, b + j))
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range((len(profile) - 1) * n, len(profile) * n)))
    ob = mesh_object("Walnut plinth | engraved Merry Christmas",
                     verts, faces, wood_mat, BASE)
    attr = ob.data.attributes.new("Carving", 'FLOAT', 'POINT')
    attr.data.foreach_set("value", np.asarray(carving, dtype=np.float32))
    ob.data.polygons[-1].use_smooth = False
    ob.data.polygons[-2].use_smooth = False
    return ob

pedestal = make_pedestal()

# ------------------------------------------------------------
# Sculpted snow interior
# ------------------------------------------------------------

def snow_height(x, y):
    r = sqrt(x*x + y*y)
    outer = min(1.0, max(0.0, (r - 2.65) / 1.95))
    wave = (
        0.028 * sin(2.15*x + 1.57*y + 0.4) +
        0.022 * sin(3.17*y - 0.72*x + 1.2) +
        0.013 * sin(4.8*x + 2.8*y) +
        0.010 * sin(5.7*y - 3.4*x) +
        0.007 * sin(8.1*x + 1.6*y)
    )
    drift = (
        0.135 * exp(-((x + 3.65)**2 / 0.82 + (y + 0.72)**2 / 1.18)) +
        0.115 * exp(-((x - 3.95)**2 / 0.58 + (y - 0.32)**2 / 1.2)) +
        0.085 * exp(-((x + 0.63)**2 / 1.45 + (y + 4.32)**2 / 0.56)) -
        0.120 * exp(-((x - 1.68)**2 / 0.70 + (y + 4.12)**2 / 0.52)) +
        0.090 * exp(-((x + 2.95)**2 / 1.1 + (y - 2.40)**2 / 0.88))
    )
    return 2.875 + wave * (0.57 + 0.85 * outer) + drift

def make_snow():
    segments = 256
    rings = []
    def edge_radius(a):
        return 4.725 + 0.012 * sin(7*a) + 0.009 * cos(11*a + 0.2)

    for radius, z in [(4.61, 1.692), (4.68, 1.73), (4.71, 1.81),
                      (4.72, 2.02), (4.73, 2.31)]:
        ring = []
        for j in range(segments):
            a = TAU*j/segments
            r = radius + (edge_radius(a) - 4.725) * 0.55
            ring.append((r*cos(a), r*sin(a), z))
        rings.append(ring)

    for t in [0.0, 0.18, 0.36, 0.53, 0.70, 0.82, 0.91, 0.97, 1.0]:
        ring = []
        for j in range(segments):
            a = TAU*j/segments
            r0 = edge_radius(a)
            r = r0 - 0.087*(1.0 - cos(t*pi/2))
            x, y = r*cos(a), r*sin(a)
            h = snow_height(x, y)
            z = 2.34 + (h - 2.34)*sin(t*pi/2)
            ring.append((x, y, z))
        rings.append(ring)

    for i in range(1, 100):
        f = 1.0 - i/100.0
        ring = []
        for j in range(segments):
            a = TAU*j/segments
            r = (edge_radius(a) - 0.087)*f
            x, y = r*cos(a), r*sin(a)
            ring.append((x, y, snow_height(x, y)))
        rings.append(ring)
    rings.append([(0, 0, snow_height(0, 0))])
    return loft("Rolling snow | softly rounded drifts", rings,
                snow_mat, SNOW)

make_snow()

# ------------------------------------------------------------
# Christmas trees
# ------------------------------------------------------------

def interpolate_table(table, value):
    if value <= table[0][0]:
        return table[0][1]
    for (a, b), (c, d) in zip(table[:-1], table[1:]):
        if value <= c:
            f = (value - a)/(c - a)
            return b + (d - b)*f
    return table[-1][1]

def tree_point(cx, cy, top, scale, angle, radius, drop):
    return Vector((cx + scale * radius * cos(angle),
                   cy + scale * radius * sin(angle),
                   top - scale * drop))

def make_star(name, center, scale, coll, yaw=0.0):
    R = 0.307 * scale
    raw = []
    for j in range(10):
        a = pi/2 + j*pi/5
        r = R if j % 2 == 0 else R*0.555
        raw.append(Vector((r*cos(a), r*sin(a))))
    border = []
    for j, p in enumerate(raw):
        p0 = raw[(j - 1) % 10]
        p1 = raw[(j + 1) % 10]
        trim = 0.135 if j % 2 == 0 else 0.19
        a = p.lerp(p0, trim)
        b = p.lerp(p1, trim)
        for k in range(8):
            t = k/8
            q = a*(1-t)**2 + p*(2*t*(1-t)) + b*t*t
            border.append(q)
        nextp = raw[(j + 1) % 10]
        nexttrim = 0.135 if (j+1) % 2 == 0 else 0.19
        c = nextp.lerp(p, nexttrim)
        for k in range(4):
            border.append(b.lerp(c, k/4))

    rings = [[(0, 0.107*scale, 0)]]
    profile = [
        (0.20,0.104),(0.40,0.096),(0.59,0.084),(0.76,0.067),
        (0.88,0.049),(0.955,0.032),(0.989,0.016),(1.0,0),
        (0.989,-0.016),(0.955,-0.032),(0.88,-0.049),
        (0.76,-0.067),(0.59,-0.084),(0.40,-0.096),(0.20,-0.104)
    ]
    for f, depth in profile:
        rr = []
        for p in border:
            a = atan2(p.y, p.x)
            relief = 1.0 + 0.102 * cos(5*(a-pi/2)) * sin(pi*f)
            rr.append((p.x*f, scale*depth*relief, p.y*f))
        rings.append(rr)
    rings.append([(0, -0.107*scale, 0)])
    ob = loft(name, rings, star_gold, coll)
    ob.location = center
    ob.rotation_euler = (radians(-7.0), radians(-3), yaw)
    return ob

def tree(cx, cy, star_z, size, coll, label, seed, larger_baubles=False):
    rng = random.Random(seed)

    def point(a, r, d):
        return tree_point(cx, cy, star_z, size, a, r, d)

    def profile_obj(name, profile, mat, segments=80):
        converted = [(r*size, -d*size) for d, r in reversed(profile)]
        return lathe(label + " | " + name, converted, mat, coll,
                     (cx, cy, star_z), segments)

    trunk_top = star_z - size*3.30
    trunk_base = 2.80
    lathe(label + " | trunk", [
        (0.18*size, trunk_base),
        (0.225*size, trunk_base+0.035),
        (0.225*size, trunk_base+0.085),
        (0.184*size, trunk_top-0.10),
        (0.16*size, trunk_top)
    ], trunk_mat, coll, (cx, cy, 0), 48)

    cone_profile = [
        (0.10,0.0),(0.15,0.040),(0.21,0.063),(0.29,0.087),
        (0.39,0.117),(0.53,0.163),(0.67,0.219),(0.81,0.279),
        (0.91,0.318),(0.975,0.336),(1.025,0.334),
        (1.064,0.314),(1.086,0.270),(1.094,0.17),(1.098,0.0)
    ]
    profile_obj("rounded crown", cone_profile, green_mats[0], 88)

    row_data = [
        (1.710, 0.652, 18, 0.03),
        (2.175, 0.849, 20, 0.18),
        (2.765, 1.120, 20, 0.035),
        (3.365, 1.385, 20, 0.176),
        (4.125, 1.765, 20, 0.015)
    ]
    leaves = []

    for row, (drop, radius, count, offset) in enumerate(row_data):
        mat = green_mats[row+1]
        length = radius * 0.865 + 0.080
        startdrop = drop - length
        base_r = radius*0.375
        core = [
            (startdrop-0.11,0.01),
            (startdrop-0.025,base_r*0.83),
            (startdrop+length*0.18,radius*0.46),
            (startdrop+length*0.40,radius*0.575),
            (startdrop+length*0.60,radius*0.695),
            (startdrop+length*0.74,radius*0.785),
            (startdrop+length*0.805,radius*0.82),
            (startdrop+length*0.845,radius*0.819),
            (startdrop+length*0.872,radius*0.765),
            (startdrop+length*0.88,radius*0.62),
            (startdrop+length*0.87,radius*0.34),
            (startdrop+length*0.85,0.0)
        ]
        profile_obj("tier %02d inner boughs" % (row+1), core,
                    green_core, 96)

        for j in range(count):
            angle = -pi/2 + TAU*j/count + offset + rng.uniform(-0.013,0.013)
            leaf_drop = drop + rng.uniform(-0.034,0.036) * (0.6+radius*0.38)
            leaf_radius = radius * rng.uniform(0.978,1.025)
            leaf_width = rng.uniform(0.985,1.075)
            leaf_bend = rng.uniform(-0.026, 0.026)
            thickness = 0.025 + radius*0.069
            start_r = radius*0.375
            actual_length = leaf_drop-startdrop

            def leaf_center(t):
                a = angle + leaf_bend*(t-0.4)
                u = 0.77*t + 0.23*t*t
                rr = start_r + (leaf_radius-start_r)*u
                dd = startdrop + actual_length*(t+0.055*t*(1-t))
                return a, rr, dd

            rings = []
            tvalues = [0.0,0.038,0.085,0.15,0.23,0.32,0.41,0.50,
                       0.59,0.665,0.725,0.775,0.82,0.86,0.90,0.93,
                       0.955,0.973,0.986,0.995,1.0]
            for t in tvalues:
                a, rr, dd = leaf_center(t)
                p = point(a, rr, dd)
                if t >= 0.99999:
                    rings.append([p])
                    continue
                radial = Vector((cos(a),sin(a),0))
                side = Vector((-sin(a),cos(a),0))
                dr = (leaf_radius-start_r)*(0.77+0.46*t)
                dz = actual_length*(1.055-0.11*t)
                normal = (radial*dz + Vector((0,0,dr))).normalized()
                round_start = 0.744
                if t > round_start:
                    s = (t-round_start)/(1.0-round_start)
                    round_factor = sqrt(max(0.0,1.0-s*s))
                else:
                    round_factor = 1.0
                width = (pi*rr/count)*leaf_width*(1.18-0.10*t)
                width *= round_factor
                thick = thickness*(0.70+0.30*sin(pi*min(1.0,t*0.81)))
                thick *= round_factor**0.74
                ring = []
                for k in range(24):
                    q = TAU*k/24
                    su = signedpow(cos(q),0.80)
                    sv = signedpow(sin(q),0.80)
                    ring.append(p + size*(side*(su*width) + normal*(sv*thick)))
                rings.append(ring)
            loft(label + " | tier %02d leaf %02d" % (row+1,j+1),
                 rings, mat, coll)
            leaves.append((row, j, count, angle, leaf_bend, startdrop,
                           actual_length, start_r, leaf_radius, thickness))

    radial_table = [
        (0.85,0.303),(1.00,0.352),(1.10,0.366),(1.22,0.435),
        (1.36,0.523),(1.48,0.602),(1.60,0.665),(1.71,0.690),
        (1.83,0.739),(2.00,0.832),(2.14,0.884),(2.25,0.912),
        (2.42,1.031),(2.53,1.102),(2.65,1.154),(2.76,1.176),
        (2.89,1.222),(3.05,1.326),(3.22,1.419),(3.35,1.452),
        (3.47,1.507),(3.61,1.586),(3.75,1.677),(3.91,1.761),
        (4.05,1.80)
    ]

    def garland_drop(turn):
        return 1.451 + 1.035*turn - 0.26*max(0.0,turn-1.87)

    wire_points = []
    for i in range(640):
        turn = -0.38 + 2.89*i/639
        d = garland_drop(turn)
        r = interpolate_table(radial_table,d)
        r += 0.008*sin(13.0*turn+0.4)
        a = -pi/2 - TAU*turn
        wire_points.append(point(a,r,d))
    tube(label+" | continuous spiral gold garland", wire_points,
         0.0228*size, garland_gold, coll, 14)
    sphere(label+" | garland upper clasp", wire_points[0], 0.026*size,
           garland_gold, coll, 20, 12)
    sphere(label+" | garland lower clasp", wire_points[-1], 0.026*size,
           garland_gold, coll, 20, 12)

    ornament_index = 0
    ball_factor = 1.39 if larger_baubles else 1.0

    def ornament(pos, rad):
        nonlocal ornament_index
        ornament_index += 1
        sphere(label+" | gold bauble %03d" % ornament_index,
               pos, rad*size*ball_factor, gold, coll, 24, 14)

    crown_balls = [
        (-1.86,0.353,0.044),(-1.18,0.416,0.048),
        (-2.32,0.575,0.046),(-0.29,0.685,0.042),
        (-1.23,0.847,0.057),(-0.96,0.988,0.045),
        (-2.92,0.761,0.047),(0.82,0.525,0.042),
        (1.78,0.866,0.050),(2.72,0.392,0.043),
        (0.31,0.918,0.048)
    ]
    for a, d, rr in crown_balls:
        cr = interpolate_table(cone_profile, d)
        ornament(point(a,cr+rr*0.62,d-0.006),rr)

    for row,j,count,angle,bend,startdrop,length,start_r,radius,thick in leaves:
        chance = 0.68 if not larger_baubles else 0.76
        if rng.random() > chance:
            continue
        t = rng.uniform(0.60,0.955)
        if rng.random() < 0.28:
            t = rng.uniform(0.865,0.957)
        a = angle + bend*(t-0.4) + rng.uniform(-0.045,0.045)
        rr = start_r+(radius-start_r)*(0.77*t+0.23*t*t)
        dd = startdrop+length*(t+0.055*t*(1-t))
        normal_r = 0.82
        normal_z = 0.57
        tipf = 1.0
        if t > 0.744:
            tipf = sqrt(max(0.0,1-((t-0.744)/0.256)**2))**0.74
        depth = thick*tipf
        ball_r = rng.uniform(0.037,0.057)*(1+0.025*row)
        b_offset = ball_r*ball_factor*0.67
        pos = point(a, rr+(depth+b_offset)*normal_r,
                    dd-(depth+b_offset)*normal_z)
        closest = min((pos-p).length_squared for p in wire_points[::3])
        if closest < (size*(ball_r*ball_factor+0.015))**2:
            pos.z -= size*(ball_r*ball_factor+0.037)
            pos += Vector((cos(a),sin(a),0))*size*0.034
        ornament(pos,ball_r)

    make_star(label+" | padded five pointed gold star",
              (cx,cy,star_z),size,coll,radians(-3 if not larger_baubles else 5))

tree(-2.255, 0.97, 7.545, 1.0, LEFT, "Evergreen A", 319)
tree(2.275, 1.00, 6.895, 0.853, RIGHT, "Evergreen B", 762, True)

# ------------------------------------------------------------
# Snow rabbit
# ------------------------------------------------------------

body = ellipsoid("Rabbit | plump snow body", (0,-0.29,3.635),
                 (1.015,0.858,0.845), rabbit_white, BUNNY,
                 segments=84,steps=52,exponent=0.925,taper=0.135)
head = ellipsoid("Rabbit | rounded snow head", (0,-0.335,4.615),
                 (0.839,0.765,0.695), rabbit_white, BUNNY,
                 segments=84,steps=52,exponent=0.925,taper=0.135)

ellipsoid("Rabbit | left ear", (-0.465,-0.085,5.405),
          (0.225,0.190,0.548), rabbit_white, BUNNY,
          rotation=(radians(-6),radians(-11),radians(3)),
          segments=48,steps=36,exponent=0.93,taper=-0.085)
ellipsoid("Rabbit | right ear", (0.467,-0.067,5.411),
          (0.227,0.190,0.542), rabbit_white, BUNNY,
          rotation=(radians(-6),radians(11),radians(-3)),
          segments=48,steps=36,exponent=0.93,taper=-0.085)

def head_front(x,z):
    v = (z-4.615)/0.695
    exponent = 0.925
    r = max(0,1-abs(v)**(2/exponent))**(exponent/2)*(1-0.135*v)
    return -0.335-0.765*sqrt(max(0,r*r-(x/0.839)**2))

for side, x in [("left",-0.340),("right",0.334)]:
    z = 4.606 if x < 0 else 4.597
    y = head_front(x,z)-0.024
    ellipsoid("Rabbit | "+side+" chocolate eye", (x,y,z),
              (0.094,0.072,0.094),eye_mat,BUNNY,
              rotation=(0,0,radians(12 if x<0 else -12)),
              segments=40,steps=22)

nose_y = head_front(-0.02,4.492)
nose_rings = []
for dy, r, dz in [
    (0.035,0.048,0.006),(0.010,0.083,0.004),(-0.022,0.097,0.0),
    (-0.062,0.092,-0.001),(-0.096,0.076,-0.004),
    (-0.125,0.055,-0.008),(-0.144,0.030,-0.011),(-0.151,0.0,-0.012)
]:
    if r == 0:
        nose_rings.append([(-0.02,nose_y+dy,4.492+dz)])
    else:
        nose_rings.append([(-0.02+r*cos(TAU*j/40),
                            nose_y+dy,
                            4.492+dz+0.98*r*sin(TAU*j/40))
                           for j in range(40)])
loft("Rabbit | orange button carrot",nose_rings,nose_mat,BUNNY)

def make_scarf():
    rings = []
    section = rounded_rect_section(0.059,0.145,0.036,6)
    for radial,zoff in section:
        ring = []
        for j in range(144):
            a = TAU*j/144
            front = -sin(a)
            center_z = 4.118 - 0.037*front + 0.035*cos(a) + 0.015*sin(2*a+0.5)
            z = center_z + zoff
            rx = 0.826-0.355*(z-4.10)+radial
            ry = 0.744-0.255*(z-4.10)+radial
            x = rx*cos(a)
            y = -0.31+ry*sin(a)
            ring.append((x,y,z))
        rings.append(ring)
    return loft("Rabbit | wrapped red scarf",rings,red_cloth,BUNNY,
                caps=False,cyclic=True)

make_scarf()

ribbon("Rabbit | longer scarf end",[
    (0.360,-1.008,4.257),
    (0.374,-1.077,4.198),
    (0.398,-1.136,4.093),
    (0.406,-1.173,3.971),
    (0.421,-1.198,3.818),
    (0.435,-1.207,3.659)
],0.196,0.066,(1,0,-0.075),scarf_shadow,BUNNY,9,0.027)

ribbon("Rabbit | front scarf end",[
    (0.305,-1.086,4.256),
    (0.306,-1.157,4.200),
    (0.305,-1.199,4.088),
    (0.294,-1.227,3.948),
    (0.283,-1.241,3.830),
    (0.279,-1.245,3.756)
],0.206,0.071,(1,0,0.038),red_cloth,BUNNY,9,0.031)

ribbon("Rabbit | folded scarf knot",[
    (0.322,-1.093,4.228),
    (0.396,-1.127,4.194),
    (0.481,-1.126,4.145),
    (0.548,-1.092,4.093)
],0.190,0.085,(0.54,0,0.84),red_cloth,BUNNY,9,0.034)

# Santa hat with a softly bent crown and a rolled wool brim.
def make_hat():
    rings = []
    for i in range(36):
        a = TAU*i/36
        ring = []
        for j in range(112):
            q = TAU*j/112
            rx = 0.405 + 0.081*cos(a)
            ry = 0.365 + 0.080*cos(a)
            x = rx*cos(q)
            y = -0.578+ry*sin(q)
            z = 5.265 + 0.078*sin(a) + 0.018*cos(q) + 0.012*sin(q)
            ring.append((x,y,z))
        rings.append(ring)
    loft("Rabbit | fluffy rolled hat brim", rings,pom_white,BUNNY,
         caps=False,cyclic=True)

    # Opposing contour points define the cross sections around the bend.
    control = [
        (-0.390,5.252, 0.393,5.265,-0.574,0.361),
        (-0.385,5.336, 0.369,5.350,-0.581,0.354),
        (-0.365,5.400, 0.309,5.444,-0.594,0.321),
        (-0.360,5.446, 0.212,5.542,-0.615,0.272),
        (-0.375,5.475, 0.087,5.634,-0.642,0.229),
        (-0.410,5.479,-0.048,5.698,-0.668,0.197),
        (-0.446,5.469,-0.178,5.720,-0.692,0.169),
        (-0.486,5.444,-0.304,5.703,-0.724,0.145),
        (-0.530,5.405,-0.417,5.656,-0.758,0.126),
        (-0.575,5.361,-0.513,5.580,-0.794,0.107),
        (-0.623,5.308,-0.587,5.492,-0.827,0.092),
        (-0.668,5.264,-0.651,5.397,-0.864,0.073),
        (-0.702,5.248,-0.692,5.329,-0.895,0.050),
        (-0.724,5.251,-0.722,5.278,-0.912,0.026)
    ]
    sections = catmull(control,5)
    rings = []
    for x1,z1,x2,z2,cy,depth in sections:
        center = Vector(((x1+x2)*0.5,cy,(z1+z2)*0.5))
        axis = Vector(((x2-x1)*0.5,0,(z2-z1)*0.5))
        ring = []
        for i in range(64):
            a = TAU*i/64
            ring.append(center + axis*cos(a) + Vector((0,depth*sin(a),0)))
        rings.append(ring)
    loft("Rabbit | floppy red Santa hat",rings,red_cloth,BUNNY)
    sphere("Rabbit | white hat pompom",(-0.735,-0.921,5.258),
           0.137,pom_white,BUNNY,44,26)

make_hat()

for i,(x,y,r) in enumerate([
    (-0.890,-1.846,0.216),
    (-0.390,-1.626,0.277),
    (0.151,-1.785,0.219)
]):
    z = snow_height(x,y)+r*0.87
    sphere("Snowball %02d" % (i+1),(x,y,z),r,rabbit_white,SNOW,48,28)

# ------------------------------------------------------------
# Patterned wrapping papers
# ------------------------------------------------------------

def wrapping_material(name,kind,base_color,phase=0.0):
    mat = new_mat(name,base_color,0.62)
    nt = mat.node_tree
    bs = nt.nodes.get("Principled BSDF")
    tc = node(nt,'ShaderNodeTexCoord',-1550,250)
    sep = node(nt,'ShaderNodeSeparateXYZ',-1350,250)
    wire(nt,tc.outputs["Object"],sep.inputs[0])
    x,y,z = sep.outputs
    geom = node(nt,'ShaderNodeNewGeometry',-1550,-240)
    ns = node(nt,'ShaderNodeSeparateXYZ',-1340,-240)
    wire(nt,geom.outputs["Normal"],ns.inputs[0])
    az = mathnode(nt,'ABSOLUTE',ns.outputs["Z"],None,-1180,-240)
    top = mathnode(nt,'GREATER_THAN',az,0.68,-1010,-240)
    side = mathnode(nt,'SUBTRACT',1.0,top,-850,-240)
    xy = mathnode(nt,'ADD',x,y,-1150,240)
    u1 = mathnode(nt,'MULTIPLY',xy,side,-950,310)
    u2 = mathnode(nt,'MULTIPLY',x,top,-950,180)
    u = mathnode(nt,'ADD',u1,u2,-770,260)
    zp = mathnode(nt,'ADD',z,phase,-1160,50)
    v1 = mathnode(nt,'MULTIPLY',zp,side,-960,40)
    v2 = mathnode(nt,'MULTIPLY',y,top,-960,-80)
    v = mathnode(nt,'ADD',v1,v2,-770,20)

    if kind == 'argyle':
        a = mathnode(nt,'DIVIDE',u,0.224,-610,290)
        b = mathnode(nt,'DIVIDE',v,0.306,-610,100)
        f = mathnode(nt,'ADD',a,b,-450,310)
        g = mathnode(nt,'SUBTRACT',a,b,-450,100)
        fi = mathnode(nt,'FLOOR',f,None,-280,310)
        gi = mathnode(nt,'FLOOR',g,None,-280,100)
        fi = mathnode(nt,'ADD',fi,40.0,-110,310)
        gi = mathnode(nt,'ADD',gi,40.0,-110,100)
        fm = mathnode(nt,'MODULO',fi,2.0,50,310)
        gm = mathnode(nt,'MODULO',gi,2.0,50,100)
        c1 = mixcolor(nt,fm,srgb("#A8393C"),srgb("#D25A58"),230,310)
        c2 = mixcolor(nt,fm,srgb("#C34C4B"),srgb("#923236"),230,100)
        col = mixcolor(nt,gm,c1,c2,420,230)
    elif kind == 'stripes':
        a = mathnode(nt,'MULTIPLY',v,0.81,-600,120)
        b = mathnode(nt,'ADD',u,a,-430,230)
        c = mathnode(nt,'DIVIDE',b,0.104,-270,230)
        d = mathnode(nt,'FRACT',c,None,-100,230)
        f = mathnode(nt,'GREATER_THAN',d,0.53,70,230)
        col = mixcolor(nt,f,srgb("#BF4D4D"),srgb("#8E3035"),290,230)
    else:
        a = mathnode(nt,'DIVIDE',v,0.186,-600,80)
        b = mathnode(nt,'FLOOR',a,None,-440,20)
        b = mathnode(nt,'MULTIPLY',b,0.5,-290,20)
        c = mathnode(nt,'DIVIDE',u,0.220,-600,300)
        c = mathnode(nt,'ADD',c,b,-420,300)
        c = mathnode(nt,'FRACT',c,None,-250,300)
        c = mathnode(nt,'SUBTRACT',c,0.5,-90,300)
        d = mathnode(nt,'FRACT',a,None,-250,130)
        d = mathnode(nt,'SUBTRACT',d,0.5,-90,130)
        c = mathnode(nt,'MULTIPLY',c,c,80,300)
        d = mathnode(nt,'MULTIPLY',d,d,80,130)
        f = mathnode(nt,'ADD',c,d,240,240)
        f = mathnode(nt,'LESS_THAN',f,0.0165,400,240)
        col = mixcolor(nt,f,srgb("#4F643C"),srgb("#C4B56E"),570,240)

    wire(nt,col,bs.inputs["Base Color"])
    bs.location = (880,180)
    nt.nodes.get("Material Output").location = (1160,180)
    add_bump(mat,185,0.065,0.004)
    return mat

papers = {
    'argyle':(
        wrapping_material("Wrapping | red harlequin diamonds",'argyle',"#BC4949",0.277),
        wrapping_material("Wrapping | diamond lid",'argyle',"#C45150",0.701)
    ),
    'dots':(
        wrapping_material("Wrapping | green with gold dots",'dots',"#52653E",0.246),
        wrapping_material("Wrapping | dotted green lid",'dots',"#546A40",0.621)
    ),
    'stripes':(
        wrapping_material("Wrapping | diagonal red stripes",'stripes',"#AD4043",0.215),
        wrapping_material("Wrapping | striped lid",'stripes',"#BC494B",0.510)
    )
}

# ------------------------------------------------------------
# Gift boxes with thick fabric bows
# ------------------------------------------------------------

def present(name,cx,cy,side,height,angle,kind,ribbon_mat,bow_scale,bow_yaw):
    base_z = snow_height(cx,cy)-0.040
    lid_h = height*0.305
    body_h = height-lid_h+0.028
    lid_side = side+0.055
    top_z = base_z+height
    paper,lid_paper = papers[kind]

    rounded_box(name+" | wrapped box",
                (cx,cy,base_z+body_h/2),
                (side,side,body_h),0.030,paper,GIFTS,angle)
    rounded_box(name+" | fitted lid",
                (cx,cy,top_z-lid_h/2),
                (lid_side,lid_side,lid_h),0.031,lid_paper,GIFTS,angle)

    def conv(p):
        x,y,z = p
        x *= bow_scale
        y *= bow_scale
        z *= bow_scale
        return (cx+x*cos(bow_yaw)-y*sin(bow_yaw),
                cy+x*sin(bow_yaw)+y*cos(bow_yaw),
                top_z+z)

    def axis(p):
        x,y,z = p
        return (x*cos(bow_yaw)-y*sin(bow_yaw),
                x*sin(bow_yaw)+y*cos(bow_yaw),z)

    for sign,side_name in [(-1,"left"),(1,"right")]:
        loop = [
            (sign*0.052,-0.006,0.125),
            (sign*0.130,0.005,0.224),
            (sign*0.233,0.020,0.323),
            (sign*0.325,0.035,0.355),
            (sign*0.405,0.040,0.329),
            (sign*0.451,0.028,0.258),
            (sign*0.437,0.008,0.179),
            (sign*0.375,-0.012,0.124),
            (sign*0.277,-0.032,0.094),
            (sign*0.164,-0.046,0.087),
            (sign*0.055,-0.052,0.098)
        ]
        ribbon(name+" | "+side_name+" bow loop",
               [conv(p) for p in loop],0.124*bow_scale,0.066*bow_scale,
               axis((0,1,0.15)),ribbon_mat,GIFTS,8,0.027*bow_scale,
               lambda t:0.81+0.19*sin(pi*t)**0.65)

    half = lid_side/2
    for sign,side_name in [(-1,"left"),(1,"right")]:
        if sign < 0:
            normal = Vector((-cos(angle),-sin(angle),0))
            tangent = Vector((-sin(angle),cos(angle),0))
        else:
            normal = Vector((sin(angle),-cos(angle),0))
            tangent = Vector((cos(angle),sin(angle),0))
        edge = Vector((cx,cy,top_z))+normal*half+tangent*(0.020*sign*bow_scale)
        center = Vector((cx,cy,top_z))
        p0 = Vector(conv((0.039*sign,-0.048,0.095)))
        p1 = center+normal*(half*0.37)+Vector((0,0,0.073*bow_scale))
        p2 = center+normal*(half*0.75)+Vector((0,0,0.052*bow_scale))
        path = [
            p0,p1,p2,
            edge-normal*0.042*bow_scale+Vector((0,0,0.042*bow_scale)),
            edge+normal*0.012*bow_scale+Vector((0,0,0.018*bow_scale)),
            edge+normal*0.044*bow_scale+Vector((0,0,-0.043*bow_scale)),
            edge+normal*0.060*bow_scale+Vector((0,0,-0.155*bow_scale)),
            edge+normal*0.087*bow_scale+tangent*(0.012*sign*bow_scale)
                +Vector((0,0,-0.245*bow_scale)),
            edge+normal*0.127*bow_scale+tangent*(0.030*sign*bow_scale)
                +Vector((0,0,-0.316*bow_scale))
        ]
        ribbon(name+" | "+side_name+" draped ribbon",
               path,0.187*bow_scale,0.043*bow_scale,tangent,
               ribbon_mat,GIFTS,8,0.017*bow_scale,
               lambda t:0.90+0.10*sin(pi*t))

    # Shorter satin lengths travel toward the two rear faces.
    for k, direction in enumerate([
        Vector((cos(angle),sin(angle),0)),
        Vector((-sin(angle),cos(angle),0))
    ]):
        tang = Vector((-direction.y,direction.x,0))
        c = Vector((cx,cy,top_z))
        edge = c+direction*half
        path = [
            c+Vector((0,0,0.042*bow_scale)),
            c+direction*half*0.55+Vector((0,0,0.031*bow_scale)),
            edge-direction*0.045*bow_scale+Vector((0,0,0.027*bow_scale)),
            edge+direction*0.013*bow_scale+Vector((0,0,0.005*bow_scale)),
            edge+direction*0.028*bow_scale+Vector((0,0,-0.052*bow_scale)),
            edge+direction*0.029*bow_scale+Vector((0,0,-0.19*bow_scale))
        ]
        ribbon(name+" | rear ribbon %d"%(k+1),
               path,0.158*bow_scale,0.034*bow_scale,tang,ribbon_mat,GIFTS,
               7,0.015*bow_scale)

    rounded_box(name+" | raised bow knot",conv((0,-0.032,0.243)),
                (0.199*bow_scale,0.268*bow_scale,0.433*bow_scale),
                0.046*bow_scale,ribbon_mat,GIFTS,bow_yaw)

present("Gift A | harlequin", -2.430,-1.910,0.984,0.830,
        radians(42.5),'argyle',cream_satin,1.0,radians(-3))
present("Gift B | evergreen", 2.285,-1.865,0.857,0.739,
        radians(40.0),'dots',red_satin,0.870,radians(4))
present("Gift C | candy stripe", 1.475,-2.985,0.716,0.610,
        radians(38.0),'stripes',cream_satin,0.748,radians(-7))

# ------------------------------------------------------------
# Transparent, closed double-wall glass dome
# ------------------------------------------------------------

def glass_material():
    mat = bpy.data.materials.new("Globe | clear polished glass")
    mat.use_nodes = True
    mat.diffuse_color = (0.83,0.89,0.95,0.13)
    nt = mat.node_tree
    nt.nodes.clear()

    out = node(nt,'ShaderNodeOutputMaterial',690,90)
    transparent = node(nt,'ShaderNodeBsdfTransparent',-330,250)
    transparent.inputs["Color"].default_value = (0.992,0.994,0.997,1.0)

    reflective = node(nt,'ShaderNodeBsdfPrincipled',-270,-100)
    reflective.inputs["Base Color"].default_value = (0.73,0.78,0.825,1)
    reflective.inputs["Metallic"].default_value = 0.94
    reflective.inputs["Roughness"].default_value = 0.085
    reflective.inputs["IOR"].default_value = 1.47

    fresnel = node(nt,'ShaderNodeFresnel',-690,30)
    fresnel.inputs["IOR"].default_value = 1.46
    strength = mathnode(nt,'MULTIPLY',fresnel.outputs[0],0.71,-480,30)
    mix = node(nt,'ShaderNodeMixShader',130,120)
    wire(nt,strength,mix.inputs[0])
    wire(nt,transparent.outputs[0],mix.inputs[1])
    wire(nt,reflective.outputs[0],mix.inputs[2])

    lightpath = node(nt,'ShaderNodeLightPath',70,-240)
    shadows = node(nt,'ShaderNodeMixShader',420,110)
    wire(nt,lightpath.outputs["Is Shadow Ray"],shadows.inputs[0])
    wire(nt,mix.outputs[0],shadows.inputs[1])
    wire(nt,transparent.outputs[0],shadows.inputs[2])
    wire(nt,shadows.outputs[0],out.inputs["Surface"])

    if hasattr(mat,"surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat,"use_transparency_overlap"):
        mat.use_transparency_overlap = True
    if hasattr(mat,"use_transparent_shadow"):
        mat.use_transparent_shadow = True
    if hasattr(mat,"use_backface_culling"):
        mat.use_backface_culling = False
    return mat

glass = glass_material()

def make_globe():
    outer_radius = 5.0
    center_z = 4.30
    thickness = 0.052
    lower_z = 1.745
    foot_r = 4.831

    def wall_radius(z):
        t = min(1.0,max(0.0,(z-lower_z)/(center_z-lower_z)))
        return foot_r+(outer_radius-foot_r)*(1.0-(1.0-t)**1.62)

    profile = []
    inner_radius = outer_radius-thickness
    profile.append((0.0,center_z+inner_radius))
    for i in range(1,101):
        a = pi/2*(1.0-i/100)
        profile.append((inner_radius*cos(a),center_z+inner_radius*sin(a)))
    for i in range(1,49):
        z = center_z-(center_z-lower_z)*i/48
        profile.append((wall_radius(z)-thickness,z))

    for i in range(1,13):
        a = pi-pi*i/12
        profile.append((foot_r-thickness/2+thickness/2*cos(a),
                        lower_z-thickness/2*sin(a)))
    for i in range(1,49):
        z = lower_z+(center_z-lower_z)*i/48
        profile.append((wall_radius(z),z))
    for i in range(1,100):
        a = pi/2*i/100
        profile.append((outer_radius*cos(a),center_z+outer_radius*sin(a)))
    profile.append((0.0,center_z+outer_radius))

    ob = lathe("Glass cloche | continuous hollow shell",profile,
               glass,GLASS,segments=256)
    return ob

globe = make_globe()

# Keep all geometry editable and leave the scene free of presentation objects.
for ob in scene.objects:
    ob.select_set(False)
bpy.context.view_layer.objects.active = None
bpy.context.view_layer.update()