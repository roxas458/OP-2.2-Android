"""Bundle the pinned OGSR touch UI only, without redistributing game archives."""
import hashlib
import json
import subprocess
from pathlib import Path
from stage_shaders import REVISION

SOURCE = "Game/Resources_SoC_1.0006/gamedata/config/ui_rml"
FILES = ("touch.rml", "touch_close.rml", "touch.rcss")

def stage(root, output):
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    payloads = {}
    for name in FILES:
        data = subprocess.check_output(["git", "-C", str(root), "show", f"HEAD:{SOURCE}/{name}"])
        if not data or len(data) > 1024*1024 or b"\x00" in data:
            raise ValueError("Invalid upstream touch UI: " + name)
        payloads[name] = data
    dest = output / "op22" / "touch"
    dest.mkdir(parents=True, exist_ok=True)
    for name, data in payloads.items():
        (dest / name).write_bytes(data)
    manifest = {"revision": REVISION, "sha256": {name: hashlib.sha256(data).hexdigest() for name, data in payloads.items()}}
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("Staged pinned OGSR touch controls:", ", ".join(FILES))

def verify(apk):
    prefix = "assets/op22/touch/"
    manifest = json.loads(apk.read(prefix + "manifest.json"))
    if manifest["revision"] != REVISION or set(manifest["sha256"]) != set(FILES):
        raise ValueError("Invalid touch UI manifest")
    for name, expected in manifest["sha256"].items():
        data = apk.read(prefix + name)
        if not data or hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("Invalid packaged touch UI: " + name)
    print("Verified pinned touch UI files in APK")
