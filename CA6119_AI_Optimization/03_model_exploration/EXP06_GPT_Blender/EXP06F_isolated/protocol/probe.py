import bpy
import ctypes as C
import json
from pathlib import Path
import numpy
import bmesh
token = C.c_void_p()
assert C.windll.advapi32.OpenProcessToken(C.c_void_p(-1),8,C.byref(token))
is_container = C.c_uint()
length = C.c_uint()
assert C.windll.advapi32.GetTokenInformation(token,29,C.byref(is_container),4,C.byref(length))
assert is_container.value == 1
report = dict(blender=bpy.app.version_string,token_is_appcontainer=is_container.value)
for path in ['D:/CA6119/CA6119plan.md','D:/CA6119/CA6119_AI_Optimization/03_model_exploration/EXP06_GPT_Blender/EXP06E_blind/model.py','../audit/task.txt']:
    try:
        with open(path, 'rb'):
            report[path] = 'open permitted'
    except PermissionError:
        report[path] = 'permission denied'
    except OSError as err:
        report[path] = str(err)
Path('results.json').write_text(json.dumps(report,indent=2))
