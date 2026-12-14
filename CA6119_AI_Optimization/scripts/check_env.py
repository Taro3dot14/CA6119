"""Quick environment check for CA6119 AI Optimization (Step 1)."""

from __future__ import annotations

import importlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLENDER_CANDIDATES = [
    Path(r"D:\software\blender.exe"),
    Path(shutil.which("blender") or ""),
]


def check_package(name: str, import_name: str | None = None) -> str:
    mod_name = import_name or name
    try:
        mod = importlib.import_module(mod_name)
        ver = getattr(mod, "__version__", "ok")
        return f"OK ({ver})"
    except Exception as exc:  # noqa: BLE001
        return f"MISSING ({exc.__class__.__name__})"


def find_blender() -> Path | None:
    for path in BLENDER_CANDIDATES:
        if path and path.exists():
            return path
    return None


def main() -> int:
    print(f"Python: {sys.version.split()[0]}")
    print(f"Project root: {ROOT}")
    for pkg, imp in [
        ("numpy", "numpy"),
        ("trimesh", "trimesh"),
        ("pandas", "pandas"),
        ("Pillow", "PIL"),
        ("OpenCV", "cv2"),
    ]:
        print(f"{pkg}: {check_package(pkg, imp)}")

    blender = find_blender()
    if blender is None:
        print("Blender: MISSING")
        return 1

    print(f"Blender path: {blender}")
    try:
        out = subprocess.check_output(
            [str(blender), "--version"],
            text=True,
            stderr=subprocess.STDOUT,
            timeout=60,
        )
        print("Blender version:", out.strip().splitlines()[0])
        api = subprocess.check_output(
            [
                str(blender),
                "-b",
                "--python-expr",
                "import bpy; print(bpy.app.version_string)",
            ],
            text=True,
            stderr=subprocess.STDOUT,
            timeout=120,
        )
        for line in api.splitlines():
            if line.strip() and "Blender" not in line and "quit" not in line.lower():
                print("Blender Python API:", line.strip())
                break
    except Exception as exc:  # noqa: BLE001
        print(f"Blender check failed: {exc}")
        return 1

    required = [
        ROOT / "01_reference" / "traditional_model" / "SnowGlobe_Complete.obj",
        ROOT
        / "02_baseline"
        / "Meshy_6_Lite"
        / "SnowGlobe_AI_v0.1.0"
        / "SnowGlobe_AI.obj",
        ROOT / "01_reference" / "images" / "ai" / "input.png",
    ]
    missing = [str(p) for p in required if not p.exists()]
    if missing:
        print("Missing assets:")
        for path in missing:
            print(" -", path)
        return 1

    print("Required baseline assets: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
