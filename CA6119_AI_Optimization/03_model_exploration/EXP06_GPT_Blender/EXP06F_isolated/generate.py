"""Run once in factory Blender using only the submitted script and original PNG."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter
import bpy
import ctypes as C
import traceback

root = Path(__file__).resolve().parent
source = root / "input" / "input.png"
script = root / "model.py"
out = root / "raw_export"
out.mkdir(exist_ok=True)
if any(out.iterdir()):
    raise FileExistsError("Choose an empty output directory for a new trial.")

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

settings = {
    "start_utc": datetime.now(timezone.utc).isoformat(),
    "blender": bpy.app.version_string,
    "input_sha256": digest(source),
    "script_sha256": digest(script),
    "runner_sha256": digest(Path(__file__)),
    "python_access_events": [],
}
if settings["input_sha256"] != "988cb5937a4af1640bb9c0a6a47d272e96b7a8bad624c3a3549a9a5910edd4a0":
    raise ValueError("The supplied input differs from the registered PNG.")
token = C.c_void_p()
assert C.windll.advapi32.OpenProcessToken(C.c_void_p(-1),8,C.byref(token))
is_container = C.c_uint()
length = C.c_uint()
assert C.windll.advapi32.GetTokenInformation(token,29,C.byref(is_container),4,C.byref(length))
settings['token_is_appcontainer'] = is_container.value
if not is_container.value:
    raise PermissionError('This trial requires an AppContainer.')
try:
    with (root.parent/'audit'/'task.txt').open('rb'):
        raise RuntimeError('Outside file was accessible.')
except PermissionError:
    settings['outside_read'] = 'permission denied'

def record_exception(kind, value, tb):
    (root/'failure.txt').write_text(''.join(traceback.format_exception(kind,value,tb)),encoding='utf8')

sys.excepthook = record_exception
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
code = compile(script.read_bytes(), str(script), "exec")
inputs = dict(__name__="__main__", __file__=str(script), INPUT_PNG=str(source))
active = False
runtime = Path(bpy.app.binary_path).resolve().parent

def audit(event, args):
    if not active:
        return
    if event in {"open", "os.listdir", "os.scandir"}:
        name = args[0]
        if not isinstance(name, (str, bytes)):
            return
        path = Path(name.decode() if isinstance(name, bytes) else name).resolve()
        settings["python_access_events"].append([event, str(path)])
        if path != source and not path.is_relative_to(runtime):
            raise PermissionError(path)
        if event == "open" and any(flag in str(args[1]) for flag in "wax+"):
            raise PermissionError(path)
    if event.startswith(("subprocess.", "socket.", "os.system", "os.spawn")):
        raise PermissionError(event)

sys.addaudithook(audit)
sys.dont_write_bytecode = True
active = True
start = perf_counter()
try:
    exec(code, inputs)
    bpy.context.view_layer.update()
except Exception:
    active = False
    (root/'failure.txt').write_text(traceback.format_exc(), encoding='utf8')
    raise
finally:
    active = False
settings["execution_seconds"] = round(perf_counter()-start, 4)
settings["scene_objects"] = len(bpy.context.scene.objects)
settings["linked_images"] = [im.filepath for im in bpy.data.images if im.source == "FILE"]
start = perf_counter()
bpy.ops.wm.obj_export(filepath=str(out / "original.obj"), forward_axis="NEGATIVE_Z",
                      up_axis="Y", export_materials=True, path_mode="RELATIVE")
for im in bpy.data.images:
    if im.source == "FILE" and not im.packed_file:
        im.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(out / "original.blend"), compress=True)
settings["export_seconds"] = round(perf_counter()-start, 4)
settings["raw_sha256"] = {p.name:digest(p) for p in sorted(out.iterdir())}
settings["sealed_utc"] = datetime.now(timezone.utc).isoformat()
(out / "seal.json").write_text(json.dumps(settings, indent=2), encoding="utf8")
print(json.dumps(settings, indent=2))
