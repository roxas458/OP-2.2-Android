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
    print("Verified optional cluster LOD pruning overlay; original headers and license retained")

if __name__ == "__main__":
    main()
