#!/usr/bin/env python3
"""Materialize upstream source trees outside the tracked project history."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".upstream"
LOCK = ROOT / "upstream/sources.json"

def git(*args, cwd):
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()

def main():
    CACHE.mkdir(exist_ok=True)
    records = []
    for entry in json.loads(LOCK.read_text()):
        path = (CACHE / entry["path"]).resolve()
        if not path.is_relative_to(CACHE.resolve()):
            raise ValueError("invalid checkout path")
        url, revision = entry["url"], entry["revision"]
        if not url.startswith("https://github.com/"):
            raise ValueError("unexpected upstream host")
        path.mkdir(parents=True, exist_ok=True)
        if not (path / ".git").exists():
            if any(path.iterdir()):
                raise RuntimeError(f"refusing to overwrite {path}")
            git("init", cwd=path)
            git("remote", "add", "origin", url, cwd=path)
        if git("remote", "get-url", "origin", cwd=path) != url:
            raise RuntimeError(f"unexpected remote in {path}")
        if git("status", "--porcelain", "--untracked-files=no", cwd=path):
            raise RuntimeError(f"tracked local changes in {path}; use a fresh checkout")
        git("fetch", "--depth=1", "origin", revision, cwd=path)
        resolved = git("rev-parse", "FETCH_HEAD", cwd=path)
        if re.fullmatch(r"[a-f0-9]{40}", revision) and resolved != revision:
            raise RuntimeError("revision mismatch")
        if entry["path"] == "ogsr":
            git("sparse-checkout", "init", "--cone", cwd=path)
            git("sparse-checkout", "set", "ogsr_engine", "3rd_party/Src", cwd=path)
        git("checkout", "--detach", resolved, cwd=path)
        records.append({**entry, "resolved": resolved})
        print(f'{entry["path"]}: {resolved}', flush=True)
        (CACHE / "resolved.json").write_text(json.dumps(records, indent=2) + "\n")
    # Keep upstream licenses and README files as obtained; do not strip source headers.
    if not (CACHE / "ogsr/LICENSE.md").is_file():
        raise RuntimeError("missing upstream license")
    print("Source preparation complete. No game assets installed.")

if __name__ == "__main__":
    main()
