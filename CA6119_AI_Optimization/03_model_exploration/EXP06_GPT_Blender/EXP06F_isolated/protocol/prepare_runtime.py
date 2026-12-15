from pathlib import Path
import shutil
src = Path('D:/software')
dest = Path('runtime')
for folder in ['4.5','blender.shared','blender.crt']:
    shutil.copytree(src/folder,dest/folder)
for pattern in ['blender.exe','blender_cpu_check.dll','api-ms-*.dll','cycles_kernel_oneapi_aot.dll','hiprt64.dll','msvcp*.dll','python*.dll','ucrtbase.dll','vcomp*.dll','vcruntime*.dll']:
    for path in src.glob(pattern):
        shutil.copy2(path,dest/path.name)
print('Blender copied')
