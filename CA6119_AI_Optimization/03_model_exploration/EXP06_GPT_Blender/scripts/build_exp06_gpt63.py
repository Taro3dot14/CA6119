"""EXP06C. Run in Blender 4.5, in background with --python-exit-code 1.
Geometry is authored in mm. Only the completed assembly is converted to metres.
"""
from datetime import datetime, timezone
from hashlib import sha256
import json
from math import cos, sin, pi, tau, sqrt, radians
from pathlib import Path
import random
import sys
from time import perf_counter

import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix

EXP = Path(__file__).resolve().parents[1]
STEM = 'EXP06C_GPT63'
OUT = EXP / 'raw_export' / STEM
SHOTS = EXP / 'screenshots' / STEM
NOTES = EXP / 'notes' / STEM
SEED = 6119
RIM = 29.46
WALL = 2.13
RADIUS = 106.195
OPENING = 198.28
BASE = 118.52
LEVEL = 60
TREES = [(-47, 19, 1, 96), (47, 19, .84, 75)]
GIFTS = [(-45, -42, 23, -22), (44, -41, 19.5, 23), (26, -66, 17, -18)]
BUNNY = (0, -13)
FONT = Path('C:/Windows/Fonts/segoescb.ttf')
rng = random.Random(SEED)


def material(name, color, rough=.48, metal=0):
    mat = bpy.data.materials.new(name.replace(' ', '_'))
    mat.use_nodes = True
    mat.diffuse_color = (*color, 1)
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metal
    return mat


def texture(mat, kind, dark, light):
    graph = mat.node_tree
    new = graph.nodes.new
    link = graph.links.new
    coord = new('ShaderNodeTexCoord')
    scale = new('ShaderNodeVectorMath')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = (12, 12, 155) if kind == 'wood' else (6, 6, 6)
    link(coord.outputs['Generated'], scale.inputs[0])
    source = scale.outputs[0]
    if kind == 'wood':
        noise = new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 2.2
        noise.inputs['Detail'].default_value = 4
        noise.inputs['Distortion'].default_value = .65
        link(source, noise.inputs[0])
        value = noise.outputs[0]
        limits = (.28, .72)
    elif kind == 'dots':
        dots = new('ShaderNodeTexVoronoi')
        dots.inputs['Scale'].default_value = 1.45
        dots.inputs['Randomness'].default_value = .42
        link(source, dots.inputs[0])
        value = dots.outputs[0]
        limits = (.17, .19)
    else:
        rotate = new('ShaderNodeVectorRotate')
        rotate.inputs['Axis'].default_value = (1, -1, 0)
        rotate.inputs['Angle'].default_value = .85
        link(source, rotate.inputs[0])
        if kind == 'checks':
            pattern = new('ShaderNodeTexChecker')
            pattern.inputs['Scale'].default_value = 1.2
            value = pattern.outputs['Fac']
        else:
            pattern = new('ShaderNodeTexWave')
            pattern.inputs['Scale'].default_value = .55
            value = pattern.outputs['Fac']
        link(rotate.outputs[0], pattern.inputs[0])
        limits = (.45, .55)
    ramp = new('ShaderNodeValToRGB')
    for element, pos, rgb in zip(ramp.color_ramp.elements, limits, (dark, light)):
        element.position = pos
        element.color = (*rgb, 1)
    link(value, ramp.inputs[0])
    bsdf = graph.nodes.get('Principled BSDF')
    link(ramp.outputs[0], bsdf.inputs['Base Color'])
    if kind == 'wood':
        bump = new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .22
        bump.inputs['Distance'].default_value = .00012
        link(value, bump.inputs['Height'])
        link(bump.outputs[0], bsdf.inputs['Normal'])
    for i, node in enumerate(reversed(list(graph.nodes))):
        if node.type not in {'BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'}:
            node.location = (-350 - 270*i, 300 if node.type != 'BUMP' else -20)


def palette():
    mats = dict(
        wood=material('Walnut', (.29, .085, .03), .38),
        cut=material('Carved walnut', (.055, .011, .004)),
        glass=material('Crystal', (.93, .97, 1), .035),
        green=material('Fir', (.05, .20, .048), .6),
        trunk=material('Bark', (.16, .047, .013)),
        gold=material('Gilt', (.98, .54, .105), .26, .73),
        cream=material('Champagne satin', (1, .73, .32), .35, .21),
        snow=material('Snow', (.90, .915, .95), .78),
        fur=material('Ivory', (.98, .92, .878), .65),
        dark=material('Cocoa', (.057, .025, .016), .27),
        red=material('Cranberry', (.57, .026, .044), .54),
        nose=material('Apricot', (.93, .22, .037)),
        checks=material('Ruby check', (.57, .05, .061)),
        dots=material('Pine dots', (.064, .18, .048)),
        stripes=material('Candy stripe', (.59, .055, .063)))
    texture(mats['wood'], 'wood', (.024, .004, .002), (.21, .049, .016))
    texture(mats['checks'], 'checks', (.37, .018, .03), (.81, .105, .13))
    texture(mats['dots'], 'dots', (.94, .74, .25), (.043, .14, .042))
    texture(mats['stripes'], 'stripes', (.33, .017, .025), (.74, .085, .092))
    # Thin, clear display shader. Keep a simple opacity for OBJ viewers.
    glass = mats['glass']
    glass.diffuse_color = (.82, .92, 1, .12)
    glass.surface_render_method = 'BLENDED'
    graph = glass.node_tree
    shader = graph.nodes.get('Principled BSDF')
    shader.inputs['Alpha'].default_value = .10
    shader.inputs['IOR'].default_value = 1.45
    shader.inputs['Transmission Weight'].default_value = 1
    mix = graph.nodes.new('ShaderNodeMixShader')
    clear = graph.nodes.new('ShaderNodeBsdfTransparent')
    gloss = graph.nodes.new('ShaderNodeBsdfAnisotropic')
    gloss.inputs['Roughness'].default_value = .04
    facing = graph.nodes.new('ShaderNodeLayerWeight')
    facing.location = (-680, 560)
    fresnel = graph.nodes.new('ShaderNodeValToRGB')
    graph.links.new(facing.outputs['Facing'], fresnel.inputs[0])
    ramp = fresnel.color_ramp
    ramp.elements[0].color = (.006, .006, .006, 1)
    ramp.elements[1].color = (.63, .63, .63, 1)
    for pos, weight in [(.48, .009), (.7, .05), (.84, .21)]:
        ramp.elements.new(pos).color = (weight, weight, weight, 1)
    clear.inputs[0].default_value = (.99, .995, 1, 1)
    gloss.inputs[0].default_value = (.55, .57, .60, 1)
    for i, node in enumerate([fresnel, clear, gloss]):
        node.location = (-360, 520 - i*170)
        graph.links.new(node.outputs[0], mix.inputs[i])
    mix.location = (0, 430)
    graph.links.new(mix.outputs[0], graph.nodes.get('Material Output').inputs[0])
    return mats


def mesh(name, verts, faces, color, smooth=True):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.materials.append(mats[color])
    if smooth:
        data.polygons.foreach_set('use_smooth', np.ones(len(faces), dtype=bool))
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def surface(rows, color, name='Surface', closed=False):
    """Stitch circular rows, reducing end poles to single vertices."""
    verts, faces, rings = [], [], []
    n = max(map(len, rows))
    for row in rows:
        start = len(verts)
        rings.append(list(range(start, start+len(row))) * (n // len(row)))
        verts.extend(row)
    if closed:
        rings.append(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            faces.append(tuple(dict.fromkeys([a[i-1], a[i], b[i], b[i-1]])))
    return mesh(name, verts, faces, color)


def lathe(profile, color, n=160, wave=None):
    rows = []
    for r, z in profile:
        if r == 0:
            rows.append([(0, 0, z)])
            continue
        row = []
        for i in range(n):
            x, y = r*cos(tau*i/n), r*sin(tau*i/n)
            row.append((x, y, z + (wave(x, y, z) if wave else 0)))
        rows.append(row)
    return surface(rows, color)


def oval(center, radii, color, tilt=0, n=28):
    x, y, z = center
    a, b, c = radii
    rows = []
    for j in range(n//2+1):
        t = pi*(2*j/n-.5)
        row = []
        for i in range(1 if j in (0, n//2) else n):
            u = a*cos(t)*cos(tau*i/n)
            w = c*sin(t)
            row.append((x+u*cos(tilt)+w*sin(tilt), y+b*cos(t)*sin(tau*i/n),
                        z+w*cos(tilt)-u*sin(tilt)))
        rows.append(row)
    return surface(rows, color)


def tube(path, radius, color, width=None, axis=(0, 1, 0), loop=False, n=12):
    """Sweep a round wire or flattened ribbon along a sampled path."""
    points = list(map(Vector, path))
    rows = []
    for i, p in enumerate(points):
        prev = points[i-1] if loop or i else p
        nxt = points[(i+1) % len(path)] if loop or i+1 < len(path) else p
        tangent = (nxt-prev).normalized()
        side = tangent.cross(Vector(axis)).normalized()
        up = side.cross(tangent)
        r = radius(i/(len(path)-1)) if callable(radius) else radius
        rows.append([p+up*(width or r)*cos(tau*k/n)+side*r*sin(tau*k/n) for k in range(n)])
    if not loop:
        rows = [[points[0]], *rows, [points[-1]]]
    return surface(rows, color, closed=loop)


def rounded_box(center, size, bevel, color):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=list(bm.verts))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=4, affect='EDGES')
    bm.verts.index_update()
    obj = mesh('Box', [v.co[:] for v in bm.verts],
               [[v.index for v in f.verts] for f in bm.faces], color, False)
    bm.free()
    obj.location = center
    return obj


def join(parts, name):
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    obj = parts[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.name = obj.data.name = name
    return obj


def subtract(obj, cutter):
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new('Cut', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.use_self = cutter.name == "Letters"
    mod.use_hole_tolerant = mod.use_self
    mod.object = cutter
    mod.material_mode = 'TRANSFER'
    bpy.ops.object.modifier_apply(modifier=mod.name)
    if not obj.data.vertices:
        raise RuntimeError(f'Empty mesh after cutting {obj.name}')
    bpy.data.objects.remove(cutter, do_unlink=True)


def cover():
    # The meridian travels up the outside and down the inside.
    profile = []
    for inset in (0, WALL):
        r = RADIUS-inset
        path = [(OPENING/2+WALL-inset, RIM), (OPENING/2+WALL-inset, 43)]
        for j in range(1, 33):
            u = j/32
            path.append((path[0][0]+(r-path[0][0])*u*u*(3-2*u), 43+(157-RADIUS)*u))
        for j in range(1, 65):
            t = pi*j/128
            path.append((r*cos(t) if j < 64 else 0, 200-RADIUS+r*sin(t)))
        profile.extend(path if inset else path[::-1])
    obj = lathe(profile[::-1], 'glass', 256)
    obj.name = 'Glass_Cover'
    return obj


def pedestal():
    base = lathe([(0, 0), (113, 0), (115, .45), (116.9, 1.9), (118, 4),
                  (BASE, 8), (BASE, 10), (BASE, 30), (118.25, 32), (117, 35),
                  (114.5, 39), (111, 42.6), (108.5, 44.2), (106, 44.7),
                  (104.9, 44.55), (104.02, 44), (104.02, RIM), (98.65, RIM),
                  (98.65, 31.5), (0, 31.5)], 'wood', 320)
    base.name = 'Wood_Base'
    font = bpy.data.curves.new('Inscription', 'FONT')
    font.body = 'Merry Christmas'
    font.font = bpy.data.fonts.load(str(FONT))
    font.align_x = font.align_y = 'CENTER'
    font.resolution_u = 8
    font.extrude = .08
    font.materials.append(mats['cut'])
    letters = bpy.data.objects.new('Letters', font)
    bpy.context.scene.collection.objects.link(letters)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = letters
    letters.select_set(True)
    bpy.ops.object.convert(target='MESH')
    bpy.context.view_layer.update()
    scale = 108 / letters.dimensions.x
    for v in letters.data.vertices:
        x, y, depth = v.co
        angle = x*scale/BASE
        r = BASE + depth*16
        v.co = (r*sin(angle), -r*cos(angle), 20+y*scale*1.15)
    bm = bmesh.new()
    bm.from_mesh(letters.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.0001)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(letters.data)
    bm.free()
    subtract(base, letters)
    for face in base.data.polygons:
        if 9.9 < face.center.z < 30.1:
            face.use_smooth = False
    return base


def snow():
    def drift(x, y, z):
        if z < 40:
            return 0
        return (sin(.14*x+.08*y)*cos(.16*y)+.55*sin(.21*x-.09*y)+
                .7*cos(.06*x+.18*y)) * min(1, (x*x+y*y)/6500)
    profile = [(0, 31.5), (98.35, 31.5), (98.62, 33), (98.62, 56),
               (98.3, 58), (97.5, 59.3), (96, 59.9)]
    profile.extend((r, LEVEL) for r in range(95, -1, -1))
    obj = lathe(profile, 'snow', 192, drift)
    pins = []
    for x, y in [p[:2] for p in TREES+GIFTS]+[BUNNY]:
        pin = lathe([(0, 55.8), (3.2, 55.8), (3.2, 65), (0, 65)], 'snow', 48)
        pin.location = (x, y, 0)
        pins.append(pin)
    subtract(obj, join(pins, 'Locators'))
    balls = [oval((x, y, LEVEL+r-.55), (r,)*3, 'snow') for x, y, r in
             [(-17, -42, 4.1), (-8, -38, 5.4), (2, -41, 4.2)]]
    return join([obj, *balls], 'Snow_Insert')


def place(parts, name, x, y, turn=0, scale=1, pin_color='trunk'):
    pin = lathe([(0, -4/scale), (3/scale, -4/scale), (3/scale, 3), (0, 3)], pin_color, 48)
    obj = join([*parts, pin], name)
    obj.location = (x, y, LEVEL)
    obj.rotation_euler.z = radians(turn)
    obj.scale = (scale,)*3
    return obj


def star():
    rows = []
    for y, radius in [(2.7, 0), (1.65, .85), (.85, 1), (-.85, 1), (-1.65, .85), (-2.7, 0)]:
        row = []
        for i in range(10 if radius else 1):
            angle = tau*i/10
            r = radius*(6.5 if i%2 == 0 else 3.85)
            row.append((r*sin(angle), y, 99+r*cos(angle)))
        rows.append(row)
    return surface(rows[::-1], 'gold')


def tree(index, x, y, scale, count):
    parts = [lathe([(0, -1), (8, -1), (8, 18), (0, 18)], 'trunk', 48), star()]
    tiers = [(7, 39, 22), (21, 33.2, 20), (35, 27.4, 18),
             (49, 21.6, 16), (62, 16, 14), (74, 9.5, 0)]
    for bottom, radius, lobes in tiers:
        rows = [[(0, 0, bottom+5)]]
        n = max(lobes*12, 64)
        for radial, h, weight in [(.54, 3, .1), (.88, .75, .8), (.96, .1, 1),
                                  (.99, .32, 1), (1, 1.3, 1), (.985, 3.2, .85),
                                  (.92, 6.5, .56), (.77, 12, .28), (.56, 18, .06),
                                  (.35, 22, 0)]:
            row = []
            for j in range(n):
                t = tau*j/n
                groove = (.5+.5*cos(t*lobes+bottom))**2 if lobes else 0
                r = radius*radial - (3.9*groove+.45*sin(3*t))*weight
                z = bottom+h+(6*groove+.6*sin(5*t))*weight
                row.append((r*cos(t), r*sin(t), z))
            rows.append(row)
        rows.append([(0, 0, bottom+24)])
        parts.append(surface(rows, 'green'))
    # Use the tier envelopes to place gold beads on the lobes.
    for i in range(count):
        if i < 36:
            layer, tier = divmod(i, 6)
        elif i < 66:
            layer, tier = divmod(i-36, 5)
            layer += 6
        else:
            layer, tier = divmod(i-66, 3)
            layer += 12
        bottom, radius, lobes = tiers[tier]
        if lobes:
            stride = 5 if lobes == 14 else 7
            t = (tau*((layer*stride) % lobes)+pi-bottom)/lobes
            h = rng.uniform(2.3, 11.8)
            r = radius*(1-.016*(h-2)-.00092*(h-2)**2)
        else:
            h = 4+layer*3
            t = 2.4*layer
            r = radius*(1-.032*(h-2))
        size = rng.uniform(.9, 1.55)
        parts.append(oval((r*cos(t), r*sin(t), bottom+h), (size,)*3, 'gold', n=14))
    path = []
    for i in range(441):
        t = tau*3.5*i/440-.7
        h = 13+66*i/440
        r = 44.35-.437*h
        path.append((r*cos(t), r*sin(t), h))
    parts.append(tube(path, (.59 if not index else .6/scale), 'gold', axis=(0, 0, 1)))
    for j in range(8, 441, 27 if index == 0 else 28):
        px, py, pz = path[j]
        parts.append(tube([(px, py, pz), (.65*px, .65*py, pz)], .47, 'gold', axis=(0, 0, 1)))
    return place(parts, ['Tree_Left', 'Tree_Right'][index], x, y, scale=scale)


def bunny():
    parts = [oval((0, 0, 14), (20.5, 16.9, 15.6), 'fur', n=56),
             oval((0, -1, 33), (16.5, 14.3, 13.9), 'fur', n=56)]
    for side in (-1, 1):
        parts.append(oval((side*9.2, 2, 50), (4.6, 4.3, 11.8), 'fur', side*.18, 36))
        parts.append(oval((side*6.2, -14.1, 32.5), (1.84, 1.57, 1.9), 'dark'))
    parts.append(oval((0, -15.3, 30.8), (1.82, 1.55, 1.8), 'nose'))
    scarf = [(14.5*cos(t), 13*sin(t), 24.8+1.3*cos(2*t+.45)) for t in np.arange(96)*tau/96]
    parts.append(tube(scarf, 2.8, 'red', 3.55, (0, 0, 1), True, 24))
    for x, z, angle in [(6, 19, .08), (9.7, 18, -.19)]:
        tail = rounded_box((x, -15.5, z), (4, 2.6, 12), .78, 'red')
        tail.rotation_euler.y = angle
        parts.append(tail)
    parts.append(oval((7.6, -15.5, 24), (3.2, 2.1, 3.1), 'red'))
    brim = [(8.5*cos(t), -4.2+8*sin(t), 45-.14*8.5*cos(t)+.95*sin(t))
            for t in np.arange(72)*tau/72]
    parts.append(tube(brim, 1.62, 'fur', axis=(0, 0, 1), loop=True, n=24))
    cap = []
    for t in np.linspace(0, 1, 48):
        cap.append((-14*t**1.55, -4.2-6*t, 44.8+8*sin(pi*t)-.6*t))
    parts.append(tube(cap, lambda t: 8.3*(1-t)**1.2+1, 'red', n=40))
    parts.append(oval(cap[-1], (2.8,)*3, 'fur'))
    return place(parts, 'Bunny', *BUNNY, pin_color='fur')


def gift(i, x, y, side, turn):
    paper = ['checks', 'dots', 'stripes'][i]
    ribbon = 'red' if i == 1 else 'cream'
    top = side*.74
    half = side*.52
    parts = [rounded_box((0, 0, top*.34-1), (side, side, top*.68+1), .65, paper),
             rounded_box((0, 0, top*.81), (half*2, half*2, top*.38), .65, paper)]
    for sign in (-1, 1):
        loop = []
        for t in np.linspace(0, tau, 48, endpoint=False):
            loop.append((sign*side*(.21-.174*cos(t)), .1*side*sin(t),
                         top+side*(.14-.089*cos(t)+.082*sin(t))))
        parts.append(tube(loop, .62, ribbon, side*.082, loop=True))
        tail = [(0, 0, top+1.3), (sign*side*.18, -half*.44, top+.8),
                (sign*side*.26, -half*.88, top+.68), (sign*side*.275, -half, top+.2),
                (sign*side*.28, -half-1, top-1.3), (sign*side*.29, -half-1.3, top-4),
                (sign*side*.34, -half-2.5, top*.51)]
        parts.append(tube(tail, .54, ribbon, side*.068, (1, 0, 0)))
    parts.append(rounded_box((0, 0, top+side*.108), (side*.17, side*.25, side*.23), 1, ribbon))
    return place(parts, ['Gift_Left', 'Gift_Right', 'Gift_Front'][i], x, y, turn, pin_color=paper)


def studio(scene, draft):
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 6 if draft else 40
    scene.cycles.seed = SEED
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.transparent_max_bounces = 12
    scene.render.resolution_x = scene.render.resolution_y = 640 if draft else 1280
    scene.render.resolution_percentage = 100
    scene.view_settings.look = 'AgX - Medium High Contrast'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    device = 'CPU'
    if 'OPTIX' in {d[0] for d in prefs.get_device_types(bpy.context)}:
        prefs.compute_device_type = 'OPTIX'
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == 'OPTIX'
            if d.use:
                device = d.name
                scene.cycles.device = 'GPU'
    scene.world = bpy.data.worlds.new('Studio')
    scene.world.use_nodes = True
    world = scene.world.node_tree
    bg = world.nodes.get('Background')
    bg.inputs[0].default_value = (.32, .34, .38, 1)
    sky = world.nodes.new('ShaderNodeLightPath')
    mix = world.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value = (.32, .34, .38, 1)
    mix.inputs[2].default_value = (.64, .64, .69, 1)
    world.links.new(sky.outputs['Is Camera Ray'], mix.inputs[0])
    world.links.new(mix.outputs[0], bg.inputs[0])
    scene.view_settings.exposure = -.55
    for name, pos, watt, size, height, color in [
        ('Softbox', (-.32, -.32, .46), 5, .25, .38, (1, .90, .81)),
        ('Bounce', (.36, -.22, .24), 2.6, .18, .32, (.83, .91, 1)),
        ('Rim', (.16, .27, .38), 6, .25, .28, (1, .9, .74))]:
        data = bpy.data.lights.new(name, 'AREA')
        data.energy, data.color = watt, color
        data.shape = 'RECTANGLE'
        data.size, data.size_y = size, height
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        obj.location = pos
        obj.rotation_euler = (Vector((0, 0, .1))-obj.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.00005))
    floor = bpy.context.object
    floor.name = 'Studio floor'
    floor.data.materials.append(material('Paper', (.57, .59, .64)))
    # Use a curve for the studio so mesh selection always yields the nine product parts.
    bpy.ops.object.convert(target='CURVE')
    floor.data.dimensions = '2D'
    floor.data.fill_mode = 'BOTH'
    floor.hide_select = True
    floor.visible_camera = False
    bpy.ops.object.camera_add()
    scene.camera = bpy.context.object
    scene.camera.data.clip_start = .001
    scene.camera.data.lens = 86
    return device


def view(scene, name, angle, elevation, span, target=(0, 0, .094)):
    camera = scene.camera
    camera.data.type = 'PERSP' if name == 'hero' else 'ORTHO'
    camera.data.ortho_scale = span
    a, b = radians(angle), radians(elevation)
    direction = Vector((sin(a)*cos(b), -cos(a)*cos(b), sin(b)))
    camera.location = Vector(target)+direction*(span*86/36)
    camera.rotation_euler = (radians(90-elevation), 0, a)
    scene.render.filepath = str(SHOTS / (name+'.png'))
    bpy.context.view_layer.update()


def measure(objects):
    parts = {}
    for obj in objects:
        data = obj.data
        vertices = np.empty(3*len(data.vertices), dtype=np.float32)
        data.vertices.foreach_get('co', vertices)
        world = vertices.reshape(-1, 3) @ np.array(obj.matrix_world.to_3x3()).T
        world = (world + np.array(obj.matrix_world.translation))*1000
        low, high = world.min(0), world.max(0)
        parts[obj.name] = dict(min_mm=low.round(4).tolist(), max_mm=high.round(4).tolist(),
            dimensions_mm=(high-low).round(4).tolist(), triangles=len(data.loop_triangles),
            vertices=len(data.vertices), faces=len(data.polygons),
            materials=sorted(m.name for m in data.materials))
        if obj.name == 'Glass_Cover':
            edge = world[np.isclose(world[:, 2], RIM, atol=.001)]
            radii = np.linalg.norm(edge[:, :2], axis=1)
            parts[obj.name].update(opening_mm=round(2*radii.min(), 4),
                                   rim_wall_mm=round(np.ptp(radii), 4))
    size = np.max([p['max_mm'] for p in parts.values()], axis=0)-np.min(
        [p['min_mm'] for p in parts.values()], axis=0)
    totals = {k: sum(p[k] for p in parts.values()) for k in ('vertices', 'faces', 'triangles')}
    assert len(parts) == 9 and np.allclose(size, [237.04, 237.04, 200], atol=.005), size
    assert abs(parts['Glass_Cover']['opening_mm']-OPENING) < .005
    return dict(dimensions_mm=size.round(4).tolist(), **totals, parts=parts)


def main():
    global mats
    draft = '--draft' in sys.argv
    if not draft:
        for folder in (OUT, NOTES, SHOTS):
            folder.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'MILLIMETERS'
    start = perf_counter()
    mats = palette()
    glass = cover()
    objects = [glass, pedestal(), snow(), bunny()]
    objects.extend(tree(i, *params) for i, params in enumerate(TREES))
    objects.extend(gift(i, *params) for i, params in enumerate(GIFTS))
    bpy.context.view_layer.update()
    for obj in objects:
        obj.data.transform(Matrix.Scale(.001, 4) @ obj.matrix_world)
        obj.matrix_world = Matrix.Identity(4)
        obj.data.name = obj.name
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    bpy.context.view_layer.update()
    build_time = perf_counter()-start
    stats = measure(objects)
    device = studio(scene, draft)
    view(scene, 'hero', 0, 10, .277)
    if draft:
        scene.render.filepath = str(EXP / 'draft.png')
        bpy.ops.render.render(write_still=True)
        return
    settings = dict(experiment='EXP06C', authoring='GPT-6.3 Astra + Blender Python',
                    blender=bpy.app.version_string, input='input/input.png',
                    input_sha256=sha256((EXP/'input/input.png').read_bytes()).hexdigest(),
                    script_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                    method='Visual reference + report dimensions, procedural hybrid',
                    seed=SEED, opening_mm=OPENING, rim_height_mm=RIM, nominal_wall_mm=WALL,
                    base_radius_mm=BASE, trees=TREES, gifts=GIFTS, bunny_xy=BUNNY,
                    font=FONT.name, renderer=scene.render.engine, device=device,
                    resolution=scene.render.resolution_x, samples=scene.cycles.samples,
                    obj_units='m', forward='-Z', up='Y')
    settings_text = json.dumps(settings, indent=2)
    print(settings_text, flush=True)
    bpy.data.texts.new('EXP06C_settings.json').write(settings_text)
    (NOTES/'settings.json').write_text(settings_text, encoding='utf8')
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = glass
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.region_3d.view_perspective = 'CAMERA'
            space.overlay.show_overlays = False
            space.shading.color_type = 'MATERIAL'
            space.shading.show_cavity = True
    glass.display_type = 'WIRE'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    export_start = perf_counter()
    bpy.ops.wm.obj_export(filepath=str(OUT/(STEM+'.obj')), export_selected_objects=True,
                          forward_axis='NEGATIVE_Z', up_axis='Y', export_materials=True)
    scene.render.filepath = '//../../screenshots/EXP06C_GPT63/hero.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(STEM+'.blend')), compress=True, relative_remap=False)
    export_time = perf_counter()-export_start
    render_start = perf_counter()
    for args in [('hero', 0, 10, .277), ('front', 0, 0, .272), ('oblique', 35, 21, .284),
                 ('back', 180, 0, .272), ('right', 90, 0, .272), ('top', 0, 90, .272),
                 ('interior', -12, 23, .213, (0, 0, .105)),
                 ('detail', 9, 14, .138, (0, -.025, .094))]:
        glass.hide_render = args[0] in ('interior', 'detail')
        view(scene, *args)
        bpy.ops.render.render(write_still=True)
    render_time = perf_counter()-render_start
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(filepath=str(OUT/(STEM+'.obj')), forward_axis='NEGATIVE_Z', up_axis='Y')
    check = measure(list(bpy.context.scene.objects))
    for key, p in stats['parts'].items():
        imported = check['parts'][key]
        assert imported['triangles'] == p['triangles'], key
        assert imported['materials'] == p['materials'], (p, imported)
        for bound in ['min_mm', 'max_mm']:
            assert np.allclose(imported[bound], p[bound], atol=.005), key
    report = dict(utc=datetime.now(timezone.utc).isoformat(), build_sec=round(build_time, 3),
                  export_sec=round(export_time, 3), render_sec=round(render_time, 3),
                  native=stats, obj_reimport=check)
    (NOTES/'metrics.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    print('Verified', stats['triangles'], build_time)


if __name__ == '__main__':
    main()
