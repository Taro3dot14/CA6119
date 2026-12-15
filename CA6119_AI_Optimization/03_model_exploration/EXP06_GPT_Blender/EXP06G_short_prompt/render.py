"""Studio views of the scaled copy. No edits are written back to either model."""
import json
from math import pi, radians
from pathlib import Path
import sys
from time import perf_counter

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parent
screens = root / 'screenshots'
bpy.ops.wm.open_mainfile(filepath=str(root/'comparison'/'scaled.blend'))
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.max_bounces = 16
scene.cycles.transmission_bounces = 12
scene.cycles.transparent_max_bounces = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = scene.render.resolution_y = 1254
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
prefs = bpy.context.preferences.addons['cycles'].preferences
hardware = 'CPU'
if 'OPTIX' in [item[0] for item in prefs.get_device_types(bpy.context)]:
    prefs.compute_device_type = 'OPTIX'
    prefs.refresh_devices()
    for device in prefs.devices:
        device.use = device.type == 'OPTIX'
        if device.use:
            hardware = device.name
            scene.cycles.device = 'GPU'

scene.world = bpy.data.worlds.new('Evaluation')
scene.world.use_nodes = True
world = scene.world.node_tree
mix = world.nodes.new('ShaderNodeMixRGB')
mix.inputs[1].default_value = (.36,.37,.39,1)
mix.inputs[2].default_value = (.76,.77,.79,1)
ray = world.nodes.new('ShaderNodeLightPath')
world.links.new(ray.outputs['Is Camera Ray'],mix.inputs[0])
world.links.new(mix.outputs[0],world.nodes['Background'].inputs[0])
center = Vector((0,0,.10))
for position,power,width in [((-.32,-.38,.46),3.6,.25),((.38,-.2,.32),1.7,.18),
                             ((.10,.28,.47),3.0,.21)]:
    lamp = bpy.data.lights.new('Panel','AREA')
    lamp.energy = power
    lamp.size = width
    obj = bpy.data.objects.new('Panel',lamp)
    scene.collection.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (center-obj.location).to_track_quat('-Z','Y').to_euler()
cam = bpy.data.objects.new('Studio',bpy.data.cameras.new('Ortho'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'ORTHO'
cam.data.clip_start = .001
bounds = json.loads((root/'notes'/'metrics.json').read_text(encoding='utf8'))['size_mm']
cam.data.ortho_scale = max(.28, max(bounds)*.00117)
views = [('preview',0,15),('front',0,0),('back',180,0),('right',90,0),
         ('top',0,90),('oblique',35,25),('solid',30,20)]
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
hide = [arg for arg in args if arg != '--studio-only']
if hide:
    views.extend([('interior',-20,22),('interior_solid',35,22)])
clay = bpy.data.materials.new('Inspection')
clay.use_nodes = True
clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.57,.57,.57,1)
start = perf_counter()
for name, azimuth, tilt in views:
    if name.startswith('interior'):
        for item in hide:
            scene.objects[item].hide_render = True
    bpy.context.view_layer.material_override = clay if name.endswith('solid') else None
    cam.rotation_euler = (pi/2-radians(tilt),0,radians(azimuth))
    cam.location = center+cam.rotation_euler.to_matrix() @ Vector((0,0,.65))
    scene.render.filepath = str(screens/(name+'.png'))
    if name == 'preview':
        for area in bpy.context.screen.areas:
            if area.type == 'VIEW_3D':
                space = area.spaces.active
                space.region_3d.view_perspective = 'CAMERA'
                space.overlay.show_overlays = False
                space.shading.color_type = 'MATERIAL'
        for item in hide:
            scene.objects[item].display_type = 'WIRE'
        scene.render.filepath = '//studio.png'
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(root/'comparison'/'studio.blend'),
                                  compress=True, relative_remap=False)
        scene.render.filepath = str(screens/(name+'.png'))
        if '--studio-only' in args:
            break
    bpy.ops.render.render(write_still=True)
params = dict(views=views,hidden_only_in_interior=hide,renderer='Cycles',samples=scene.cycles.samples,
              hardware=hardware,projection='orthographic',span_m=cam.data.ortho_scale,
              resolution=scene.render.resolution_x,seconds=round(perf_counter()-start,3))
if '--studio-only' not in sys.argv:
    (root/'notes'/'renders.json').write_text(json.dumps(params,indent=2),encoding='utf8')

