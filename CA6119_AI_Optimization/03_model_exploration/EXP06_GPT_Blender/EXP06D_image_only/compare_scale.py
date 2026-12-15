"""Post-generation operation only. Run after from_image.py in a new Blender process."""
import json
from pathlib import Path

import bpy
import numpy as np

root = Path(__file__).resolve().parent
native = root/'raw_export'/'EXP06D_raw'
target = root/'comparison'/'EXP06D_200mm'
target.parent.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(native.with_suffix('.blend')))
scene = bpy.context.scene


def summary():
    bpy.context.view_layer.update()
    parts = {}
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH':
            continue
        geo = obj.data
        coords = np.empty(3*len(geo.vertices),dtype=np.float32)
        geo.vertices.foreach_get('co',coords)
        matrix = np.array(obj.matrix_world)
        world = coords.reshape(-1,3) @ matrix[:3,:3].T+matrix[:3,3]
        parts[obj.name] = dict(min=world.min(axis=0).tolist(),max=world.max(axis=0).tolist(),
                               vertices=len(geo.vertices),faces=len(geo.polygons),
                               triangles=len(geo.loop_triangles),
                               materials=sorted(mat.name for mat in geo.materials))
    lo = np.min([p['min'] for p in parts.values()],axis=0)
    hi = np.max([p['max'] for p in parts.values()],axis=0)
    counts = {key:sum(part[key] for part in parts.values()) for key in ['vertices','faces','triangles']}
    return dict(dimensions=(hi-lo).tolist(),**counts,parts=parts)


def verify(a,b,factor=1):
    assert a['parts'].keys() == b['parts'].keys()
    for name,p in a['parts'].items():
        q = b['parts'][name]
        for key in ['triangles','materials']:
            assert p[key]==q[key], (name,key,p[key],q[key])
        for key in ['min','max']:
            assert np.allclose(np.array(p[key])*factor,q[key],atol=1.2e-6,rtol=0), (name,key)


raw = summary()
scale = .2/raw['dimensions'][2]
for obj in scene.objects:
    obj.location *= scale
    if obj.type == 'MESH':
        obj.scale *= scale
    elif obj.type == 'CAMERA':
        obj.data.ortho_scale *= scale
    elif obj.type == 'LIGHT':
        obj.data.size *= scale
        obj.data.energy *= scale**2
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'MILLIMETERS'
scene.render.filepath = '//scaled_render.png'
metric = summary()
verify(raw,metric,scale)
bpy.context.preferences.filepaths.save_version = 0
texture = bpy.data.images['input.png']
texture.unpack(method='USE_ORIGINAL')
texture.filepath = str(root/'input'/'input.png')
bpy.ops.wm.obj_export(filepath=str(target.with_suffix('.obj')),forward_axis='NEGATIVE_Z',
                      up_axis='Y',path_mode='RELATIVE')
texture.pack()
texture.filepath = '//../input/input.png'
bpy.ops.wm.save_as_mainfile(filepath=str(target.with_suffix('.blend')),compress=True,
                            relative_remap=False)
report = dict(raw_units='image widths',raw=raw,uniform_factor=scale,
              scaled_mm=(np.array(metric['dimensions'])*1000).round(4).tolist(),scaled_m=metric)
for path,expected in [(native,raw),(target,metric)]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(filepath=str(path.with_suffix('.obj')),forward_axis='NEGATIVE_Z',up_axis='Y')
    imported = summary()
    verify(expected,imported)
    image = bpy.data.images['input.png']
    assert Path(bpy.path.abspath(image.filepath)).resolve() == root/'input'/'input.png'
    assert image.size[0] > 0 and image.has_data
    report[path.stem+'_obj'] = imported
(root/'notes'/'measurements.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('Verified',report['scaled_mm'],raw['triangles'],scale)
