"""Read-only pre-build overlay audit against the exact upstream Git objects.

No NDK, APK, game assets or device is required. The checkout must already
contain the locked commit (tools/fetch_upstream.py). All changes are simulated
in memory, using the same adapters as the build wrapper.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import patch_renderer as renderer
import patch_localization as loc
import patch_legacy_tables as tables
import patch_legacy_xml as xml
import patch_legacy_lua as lua
import patch_legacy_menu as menu
import patch_rml_vfs as vfs
import patch_legacy_input as controls
import patch_config as config
import patch_legacy_resources as resources
import patch_mobile_runtime as runtime
import patch_inventory_ui as inv
import patch_game_lifecycle as lifecycle
from stage_touch_ui import SOURCE, FILES
from stage_shaders import REQUIRED, valid_spirv

ROOT = Path(__file__).resolve().parents[1]
def plan():
    return [
        (renderer, [(renderer.RELATIVE, renderer.adapt), (renderer.HW_RELATIVE, renderer.adapt_hw)]),
        (loc, [("ogsr_engine/xrGame/console_commands.cpp", loc.adapt_console),
               ("ogsr_engine/xrGame/string_table.cpp", loc.adapt_table)]),
        (tables, [(tables.RELATIVE, tables.adapt)]),
        (xml, [(xml.RELATIVE, xml.adapt)]),
        (lua, [(lua.RELATIVE, lua.adapt)]),
        (menu, [(menu.RELATIVE, menu.adapt)]),
        (vfs, [(vfs.RELATIVE, vfs.adapt)]),
        (controls, [(controls.RELATIVE, controls.adapt)]),
        (config, [(config.RELATIVE, config.adapt)]),
        (resources, [(resources.TEXTURE, lambda data: resources.adapt(data, resources.DDS_PATCHES)),
                     (resources.MODEL, lambda data: resources.adapt(data, resources.MODEL_PATCHES))]),
        (runtime, [(p, lambda data, patches=patches: runtime.adapt(data, patches)) for p, patches in runtime.PATCHES.items()]),
        (inv, [(inv.RELATIVE, inv.adapt)]),
        (lifecycle, [(p, lambda data, patches=patches: lifecycle.adapt(data, patches)) for p, patches in lifecycle.PATCHES.items()]),
    ]

def check_order(build_text, steps):
    actual = re.findall(r'^\s*python3 tools/(patch_[a-z_]+)\.py "\$src"\s*$', build_text, re.M)
    expected = [module.__name__ for module, _ in steps]
    if actual != expected:
        raise ValueError(f"Overlay order differs from build wrapper: {actual} != {expected}")

def simulate(read, steps):
    cache = {}
    report = []
    for module, files in steps:
        if module.REVISION != loc.REVISION:
            raise ValueError(f"Overlay revision mismatch: {module.__name__}")
        for path, adapt in files:
            try:
                original = cache[path] if path in cache else read(path)
                changed = adapt(original)
                if changed == original:
                    raise ValueError("Overlay made no change to its input")
                if adapt(changed) != changed:
                    raise ValueError("Overlay not idempotent when applied twice in isolation")
            except Exception as exc:
                raise ValueError(f"{module.__name__} -> {path}: {exc}") from exc
            cache[path] = changed
            report.append({"overlay": module.__name__, "path": path,
                           "before_sha256": hashlib.sha256(original).hexdigest(),
                           "after_sha256": hashlib.sha256(changed).hexdigest()})
    return report

def inspect(root):
    root = Path(root)
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args])
    if git("rev-parse", "HEAD").decode().strip() != loc.REVISION:
        raise ValueError("Unexpected upstream HEAD; do not silently change the pin")
    def read(path):
        return git("show", loc.REVISION + ":" + path)
    steps = plan()
    check_order((ROOT / "tools/build_engine.sh").read_text(), steps)
    report = simulate(read, steps)
    for name in FILES:
        data = read(SOURCE + "/" + name)
        if not data or len(data) > 1024*1024 or b"\x00" in data:
            raise ValueError("Invalid pinned touch asset: " + name)
    for name in sorted(REQUIRED):
        if not valid_spirv(read("ogsr_engine/Layers/xrRenderVulkan/shaders/" + name)):
            raise ValueError("Invalid pinned shader: " + name)
    for name in ("legacy_menu.rml", "legacy_inventory.rml"):
        import xml.etree.ElementTree as ET
        ET.parse(ROOT / "native/compat" / name)
    return {"revision": loc.REVISION, "overlays": report,
            "unique_source_files": len({r["path"] for r in report}),
            "touch_files_checked": len(FILES), "required_shaders_checked": len(REQUIRED),
            "scope": "Source transformation and asset preflight only; no native compilation or gameplay verification."}

def verify_applied(root, report):
    root = Path(root)
    if report["revision"] != loc.REVISION:
        raise ValueError("Audit report revision mismatch")
    expected = {}
    for entry in report["overlays"]:
        expected[entry["path"]] = entry["after_sha256"]
    planned = {path for _, files in plan() for path, _ in files}
    if set(expected) != planned:
        raise ValueError("Audit report does not cover every planned source file")
    for path, digest in expected.items():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != digest:
            raise ValueError("Applied overlay differs from audited source: " + path)
    generated = {
        str(Path(tables.RELATIVE).parent / "op22_localization_text.hpp"):
            (ROOT / "native/compat/localization_text.hpp").read_bytes(),
        str(Path(xml.RELATIVE).parent / "op22_xml_paths.hpp"):
            (ROOT / "native/compat/xml_paths.hpp").read_bytes(),
        str(Path(resources.TEXTURE).parent / "op22_asset_bounds.hpp"):
            (ROOT / "native/compat/asset_bounds.hpp").read_bytes(),
        str(Path(menu.RELATIVE).parent / "op22_compat_menu.hpp"):
            menu.make_header((ROOT / "native/compat/legacy_menu.rml").read_bytes()),
        str(Path(inv.RELATIVE).parent / "op22_compat_inventory.hpp"):
            inv.make_header((ROOT / "native/compat/legacy_inventory.rml").read_bytes()),
    }
    for path, data in generated.items():
        if (root / path).read_bytes() != data:
            raise ValueError("Generated compatibility header mismatch: " + path)
    print(f"Verified {len(expected)} patched source files and {len(generated)} generated headers against the audit")
    return len(expected)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("upstream", type=Path)
    p.add_argument("--report", type=Path, default=Path("overlay-audit.json"))
    p.add_argument("--verify-applied", action="store_true")
    args = p.parse_args()
    try:
        if args.verify_applied:
            verify_applied(args.upstream, json.loads(args.report.read_text()))
            sys.exit(0)
        result = inspect(args.upstream)
        args.report.write_text(json.dumps(result, indent=2) + "\n")
        print(f"Preflight passed: {len(result['overlays'])} transformations, {result['unique_source_files']} upstream files.")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f"Preflight failed: {exc}", file=sys.stderr)
        sys.exit(1)
