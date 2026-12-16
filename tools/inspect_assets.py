#!/usr/bin/env python3
"""Read-only inventory of an existing local game directory; not an archive decoder."""
import argparse
import json
from pathlib import Path

def inspect(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("game root is not a directory")
    entries = sorted(root.iterdir(), key=lambda p: p.name.casefold())
    archives = []
    for p in entries:
        name = p.name.casefold()
        if p.is_file() and (".db" in name and name.rsplit(".db", 1)[1].isalnum() or name.endswith(".db")):
            archives.append({"name": p.name, "bytes": p.stat().st_size})
    return {"has_fsgame": any(p.name.casefold() == "fsgame.ltx" and p.is_file() for p in entries),
            "has_gamedata": any(p.name.casefold() == "gamedata" and p.is_dir() for p in entries),
            "archive_candidates": archives,
            "compatibility_verified": False}
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    args = parser.parse_args()
    print(json.dumps(inspect(args.root), ensure_ascii=False, indent=2))
