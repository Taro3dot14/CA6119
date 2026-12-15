"""Read-only assessment of the sealed model plus a uniformly scaled comparison copy."""
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import bpy
from mathutils import Matrix, Vector
import numpy as np

root = Path(__file__).resolve().parent
raw = root / 'raw_export'
output = root / 'comparison'
notes = root / 'notes'
seal = json.loads((raw / 'seal.json').read_text(encoding='utf8'))
for filename, expected in seal['raw_sha256'].items():
    assert sha256((raw / filename).read_bytes()).hexdigest() == expected
for name, path in [('input', 'input/input.png'), ('script','model.py'), ('runner','generate.py')]:
    assert sha256((root / path).read_bytes()).hexdigest() == seal[name + '_sha256']


def metrics():
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    objects = {}
    for obj in bpy.context.scene.objects:
        if obj.type not in {'MESH','CURVE','FONT','SURFACE'}:
            continue
        evaluated = obj.evaluated_get(graph)
        data = evaluated.to_mesh()
        if not data.vertices:
            evaluated.to_mesh_clear()
            continue
        coords = np.empty(len(data.vertices)*3, dtype=np.float32)
        data.vertices.foreach_get('co', coords)
        transform = np.asarray(evaluated.matrix_world)
        world = coords.reshape(-1,3) @ transform[:3,:3].T + transform[:3,3]
        objects[obj.name] = dict(vertices=len(data.vertices), faces=len(data.polygons),
                                 triangles=len(data.loop_triangles),
                                 min=world.min(axis=0).tolist(), max=world.max(axis=0).tolist(),
                                 materials=[m.name if m else None for m in data.materials])
        evaluated.to_mesh_clear()
    lo = np.min([item['min'] for item in objects.values()], axis=0)
    hi = np.max([item['max'] for item in objects.values()], axis=0)
    totals = {key:sum(item[key] for item in objects.values())
              for key in ['vertices','faces','triangles']}
    return dict(min=lo.tolist(), max=hi.tolist(), dimensions=(hi-lo).tolist(),
                object_count=len(objects), **totals, objects=objects)


bpy.ops.wm.open_mainfile(filepath=str(raw / 'original.blend'))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
original = metrics()
factor = .2/original['dimensions'][2]
lo, hi = Vector(original['min']), Vector(original['max'])
origin = Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
change = Matrix.Scale(factor,4) @ Matrix.Translation(-origin)
for obj in scene.objects:
    if obj.parent is None:
        obj.matrix_world = change @ obj.matrix_world
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1
scene.unit_settings.length_unit = 'MILLIMETERS'
scaled = metrics()
for name, item in original['objects'].items():
    copy = scaled['objects'][name]
    assert copy['triangles'] == item['triangles']
    for bound in ('min','max'):
        assert np.allclose(change @ Vector(item[bound]),copy[bound],atol=1e-6,rtol=0)
dimensions = np.array(scaled['dimensions'])*1000
assert abs(dimensions[2]-200)<.002
reference = np.array([237.04,237.04])
report = dict(raw=original, scaled=scaled, scale=factor, raw_origin=list(origin),
              size_mm=dimensions.round(4).tolist(), reference_xy_mm=reference.tolist(),
              deviation_pct=((dimensions[:2]/reference-1)*100).round(4).tolist())
for im in bpy.data.images:
    if im.source == 'FILE' and im.name.startswith('input'):
        im.filepath = str(root / 'input' / 'input.png')
bpy.ops.wm.obj_export(filepath=str(output/'scaled.obj'), forward_axis='NEGATIVE_Z',
                      up_axis='Y', export_materials=True, path_mode='RELATIVE')
bpy.ops.wm.save_as_mainfile(filepath=str(output/'scaled.blend'), compress=True)
for file, expected in [(raw/'original.obj',original),(output/'scaled.obj',scaled)]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(filepath=str(file),forward_axis='NEGATIVE_Z',up_axis='Y')
    result = metrics()
    error = max(float(np.max(np.abs(np.subtract(result[key],expected[key])))) for key in ['min','max'])
    report[file.stem+'_reimport'] = dict(max_abs_bound_error=error,
        triangle_delta=result['triangles']-expected['triangles'],
        **{key:value for key,value in result.items() if key!='objects'})
(notes/'metrics.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('Scaled dimensions in mm',report['size_mm'],'signed deviation in %',report['deviation_pct'])
print('Objects',original['object_count'],'triangles',original['triangles'])

