"""Check ELF architecture, dependencies and the SDL entry point of staged libraries."""
import re
import subprocess
import sys
from pathlib import Path

SYSTEM = {"libc.so", "libm.so", "libdl.so", "liblog.so", "libandroid.so",
          "libvulkan.so", "libEGL.so", "libGLESv1_CM.so", "libGLESv2.so", "libGLESv3.so",
          "libOpenSLES.so", "libaaudio.so", "libz.so", "libatomic.so",
          "libjnigraphics.so", "libmediandk.so", "libnativewindow.so"}

def missing_dependencies(dynamic, available):
    needed = set(re.findall(r"Shared library: \[([^\]]+)\]", dynamic))
    return needed - set(available) - SYSTEM

def verify(readelf, root):
    root = Path(root)
    names = {p.name for p in root.glob("*.so") if p.is_file()}
    required = {"libmain.so", "libSDL2.so", "libc++_shared.so"}
    if not required <= names:
        raise ValueError(f"Missing runtime: {required-names}")
    def read(*args):
        return subprocess.check_output([readelf, *map(str,args)], text=True)
    for name in sorted(names):
        p = root / name
        header = read("-h", p)
        if "AArch64" not in header or "ELF64" not in header or "DYN" not in header:
            raise ValueError(f"Not an ARM64 shared object: {name}")
        dynamic = read("-d", p)
        missing = missing_dependencies(dynamic, names)
        if missing:
            raise ValueError(f"{name}: unresolved packaged dependencies {missing}")
    symbols = read("--dyn-syms", "--wide", root / "libmain.so")
    if not any(line.rstrip().endswith(" SDL_main") and " UND " not in line for line in symbols.splitlines()):
        raise ValueError("SDL_main export not found")
    print("ARM64 runtime checks passed; no device compatibility claimed.")
if __name__ == "__main__":
    verify(sys.argv[1], sys.argv[2])
