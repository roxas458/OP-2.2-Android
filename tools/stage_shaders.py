"""Stage real SPIR-V files from the pinned OGSR checkout, not game assets."""
import hashlib
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path

REVISION = "fe9205c557dcb36eac284a7c60b340b434dfd0b9"
REQUIRED = set("""bloom_blur.frag.spv bloom_build.frag.spv gi_froxel.comp.spv gi_probe_sh.comp.spv gp_build.comp.spv gp_emit.comp.spv gp_init.comp.spv gp_particle.vert.spv gp_particle_tex.frag.spv gp_reset.comp.spv gp_simulate.comp.spv gp_sort_hist.comp.spv gp_sort_scan.comp.spv gp_sort_scatter.comp.spv ibl_prefilter.comp.spv motion_vec.frag.spv motion_vec_debug.frag.spv particle.frag.spv particle.vert.spv sky.frag.spv sky.vert.spv snow_mesh.frag.spv snow_mesh.vert.spv ssao.frag.spv ssao_blur.frag.spv tonemap.frag.spv tonemap.vert.spv ui.frag.spv ui.vert.spv vol_inject.comp.spv vol_integrate.comp.spv world_lmap.frag.spv world_lmap.vert.spv world_lmap_earlyz.frag.spv world_lmap_fade.frag.spv world_lmap_fade.vert.spv world_lmap_fade_earlyz.frag.spv world_lmap_inst.vert.spv world_vlit.frag.spv world_vlit.vert.spv world_vlit_earlyz.frag.spv world_vlit_fade.frag.spv world_vlit_fade.vert.spv world_vlit_fade_earlyz.frag.spv world_vlit_inst.vert.spv""".split())

def valid_spirv(data):
    return len(data) >= 20 and len(data) % 4 == 0 and struct.unpack_from("<I", data)[0] == 0x07230203

def stage(source, output):
    files = sorted(source.glob("*.spv"))
    missing = REQUIRED - {p.name for p in files}
    if missing:
        raise ValueError("Missing upstream shaders: " + ", ".join(sorted(missing)))
    records = {}
    for p in files:
        data = p.read_bytes()
        if not valid_spirv(data):
            raise ValueError("Invalid SPIR-V: " + p.name)
        records[p.name] = hashlib.sha256(data).hexdigest()
    dest = output / "op22" / "shaders"
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob("*.spv"):
        if old.name not in records:
            old.unlink()
    for p in files:
        shutil.copyfile(p, dest / p.name)
    (dest / "manifest.json").write_text(json.dumps({"revision": REVISION, "sha256": records}, indent=2) + "\n")
    print(f"Staged {len(files)} validated SPIR-V files ({len(REQUIRED)} crash-log requirements).")

def main():
    root, output = map(Path, sys.argv[1:])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    stage(root / "ogsr_engine/Layers/xrRenderVulkan/shaders", output)
    from stage_touch_ui import stage as stage_touch
    stage_touch(root, output)
    # Locate only the exact engine preset at the pinned revision; never copy whole Game trees.
    paths = subprocess.check_output(["git", "-C", str(root), "ls-tree", "-r", "--name-only", "HEAD"], text=True).splitlines()
    candidates = [p for p in paths if p.rsplit("/", 1)[-1] == "rspec_vk_switch.ltx"]
    config = output / "op22" / "config"
    config.mkdir(parents=True, exist_ok=True)
    preset = config / "rspec_vk_switch.ltx"
    preset.unlink(missing_ok=True)
    if len(candidates) == 1:
        data = subprocess.check_output(["git", "-C", str(root), "show", "HEAD:" + candidates[0]])
        if data and len(data) <= 1024*1024 and b"\x00" not in data:
            preset.write_bytes(data)
            print("Staged pinned Vulkan preset:", candidates[0])
        else:
            print("WARNING: invalid upstream Vulkan preset; not staged")
    else:
        print("WARNING: Vulkan preset absent or ambiguous; no invented preset installed")

if __name__ == "__main__":
    main()
