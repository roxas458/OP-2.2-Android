"""Read-only format clues. Does not decrypt, extract, or certify X-Ray archives."""
import argparse
import json
import re
import struct
from pathlib import Path

def probe(path):
    path = Path(path)
    size = path.stat().st_size
    with path.open("rb") as f:
        header = f.read(12)
    result = {"name": path.name, "size": size, "format_hint": "unknown", "verified": False}
    if header.startswith(b"hsqs"):
        result["format_hint"] = "squashfs-magic"
    elif len(header) >= 8:
        chunk, length = struct.unpack_from("<II", header)
        if length <= size - 8:
            result.update(format_hint="possible-chunk-header", first_chunk=chunk & 0x7fffffff,
                          compressed_flag=bool(chunk & 0x80000000), first_length=length)
    return result

def inventory(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("game root is not a directory")
    return [probe(p) for p in sorted(root.iterdir()) if p.is_file() and not p.is_symlink()
            and re.search(r"\.(db[a-z0-9_]*|xdb|sq[a-z0-9_]*)$",p.name,re.I)]
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    print(json.dumps(inventory(parser.parse_args().root),ensure_ascii=False,indent=2))
