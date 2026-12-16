"""Verify native APK and real shader contents before optional upload."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path
from stage_shaders import REQUIRED, REVISION, valid_spirv

def verify(path):
    with zipfile.ZipFile(path) as apk:
        names = set(apk.namelist())
        libs = {"lib/arm64-v8a/" + n for n in ("libmain.so", "libSDL2.so", "libc++_shared.so", "libop22_platform.so")}
        if not libs <= names:
            raise ValueError(f"Missing native libraries: {libs - names}")
        prefix = "assets/op22/shaders/"
        manifest = json.loads(apk.read(prefix + "manifest.json"))
        hashes = manifest["sha256"]
        if manifest["revision"] != REVISION or not REQUIRED <= set(hashes):
            raise ValueError("Invalid shader manifest")
        for name, digest in hashes.items():
            data = apk.read(prefix + name)
            if not valid_spirv(data) or hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Invalid packaged shader: " + name)
        print("\n".join(sorted(libs)))
        print(f"Verified {len(hashes)} SPIR-V files inside APK")
        print("Device rendering and gameplay still require real testing.")

if __name__ == "__main__":
    verify(Path(sys.argv[1]))
    from stage_touch_ui import verify as verify_touch
    with zipfile.ZipFile(sys.argv[1]) as apk:
        verify_touch(apk)
