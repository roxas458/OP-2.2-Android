"""Check the known upstream alternative to OGSR's guarded-size patch."""
import subprocess
import sys
from pathlib import Path

REVISION = "e84d276f0c867b7411002caac103343591dc974f"
EXPECTED = """#else
static size_t mi_page_usable_size_of(const mi_page_t* page, const mi_block_t* block, bool is_guarded) {
  MI_UNUSED(block);
  if (is_guarded) {
    const size_t bsize = mi_page_block_size(page);
    return (bsize - _mi_os_page_size());
  }
  else {
    return mi_page_usable_block_size(page);
  }
}"""

def has_upstream_fix(revision, source):
    return revision == REVISION and EXPECTED in source

def main():
    root = Path(sys.argv[1])
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    source = (root / "src/free.c").read_text(encoding="utf-8")
    if not has_upstream_fix(revision, source):
        print("Guarded-size correction not recognized in pinned source", file=sys.stderr)
        return 1
    print("Verified non-padding guarded-size implementation at", revision)
    return 0
if __name__ == "__main__":
    sys.exit(main())
