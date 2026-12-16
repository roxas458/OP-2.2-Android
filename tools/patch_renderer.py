"""Apply a small, revision-checked source compatibility overlay to OGSR 2."""
import subprocess
import sys
from pathlib import Path

REVISION = "fe9205c557dcb36eac284a7c60b340b434dfd0b9"
RELATIVE = "ogsr_engine/Layers/xrRenderVulkan/vk_world_gpu.cpp"
OLD = b"            cfg.simplify_prune = true;"
NEW = b"""            // OP-2.2 Android: enable shell pruning only if the cluster LOD API supports it.
            []<typename Config>(Config& value) {
                if constexpr (requires { value.simplify_prune = true; }) {
                    value.simplify_prune = true;
                }
            }(cfg);"""

def adapt(source):
    if source.count(NEW) == 1 and OLD not in source:
        return source
    if source.count(OLD) != 1 or NEW in source:
        raise ValueError("Unexpected cluster LOD source; inspect the upstream revision")
    return source.replace(OLD, NEW, 1)

HW_RELATIVE = "ogsr_engine/Layers/xrRenderVulkan/HW_Vulkan.cpp"
NGX_INCLUDE = b'#include "nvsdk_ngx_vk.h"'
NGX_GUARD = b'#if !defined(__aarch64__)\n#include "nvsdk_ngx_vk.h"'
def adapt_hw(source):
    if source.count(NGX_GUARD) == 1:
        return source
    if source.count(NGX_INCLUDE) != 1:
        raise ValueError("Unexpected NVIDIA NGX include")
    start = source.index(NGX_INCLUDE)
    end = source.index(b"\n", start)
    # Keep the original include and trailing comment, but only on the platforms
    # where the upstream NGX feature query is actually compiled.
    return source[:start] + b"#if !defined(__aarch64__)\n" + source[start:end] + b"\n#endif" + source[end:]

def main():
    root = Path(sys.argv[1])
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    if revision != REVISION:
        raise ValueError("Unexpected OGSR revision")
    path = root / RELATIVE
    before = path.read_bytes()
    after = adapt(before)
    if after != before:
        path.write_bytes(after)
    hw = root / HW_RELATIVE
    before = hw.read_bytes()
    after = adapt_hw(before)
    if after != before:
        hw.write_bytes(after)
    print("Verified cluster LOD and ARM64 NGX include overlays; original notices retained")

if __name__ == "__main__":
    main()
