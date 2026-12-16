"""Read-only, heuristic inventory of loose OP-2.2 scripts vs OGSR binding names.

Run on the maintainer's own extracted resources; never upload or modify game data.
A name found in a C++ binding is not proof of signature or namespace compatibility.
Dynamic Lua calls, packed archives and native extensions require separate review.
"""
import argparse
import collections
import json
import re
from pathlib import Path

MODULES = ("level", "game", "rml", "main_menu", "actor", "device")
CALL = re.compile(r"\b(" + "|".join(MODULES) + r")\s*[.:]\s*([A-Za-z_]\w*)\s*\(")
EXPORT = re.compile(r'\b(?:def|def_readwrite|def_readonly|property)\s*\(\s*"([A-Za-z_]\w*)"')
# Mask comments/quoted text with spaces, keeping line numbers for local review.
MASK = re.compile(r"""--\[\[(?:.|\n)*?\]\]|--[^\n]*|\[\[(?:.|\n)*?\]\]|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""")

def masked(text):
    return MASK.sub(lambda m: "".join("\n" if c == "\n" else " " for c in m.group()), text)

def inspect(game_root, engine_root):
    root, engine = Path(game_root), Path(engine_root)
    scripts = root / "gamedata" / "scripts"
    if not scripts.is_dir() and (root / "scripts").is_dir():
        scripts = root / "scripts"
    if not scripts.is_dir():
        raise ValueError("No loose scripts directory; packed archives are not inspected")
    source = engine / "ogsr_engine"
    if not source.is_dir():
        raise ValueError("Expected OGSR checkout containing ogsr_engine")
    exports = set()
    for module in ("xrGame", "COMMON_AI"):
        for p in (source / module).rglob("*.cpp"):
            if not p.is_symlink() and p.stat().st_size <= 16*1024*1024:
                exports.update(EXPORT.findall(p.read_text(encoding="utf-8", errors="replace")))
    if not exports:
        raise ValueError("No engine binding names detected")
    calls = collections.defaultdict(list)
    scanned = 0
    for p in sorted(scripts.rglob("*")):
        if p.is_symlink() or not p.is_file() or p.suffix.lower() not in (".script", ".lua"):
            continue
        if p.stat().st_size > 16*1024*1024:
            raise ValueError("Script exceeds scan size limit: " + p.name)
        scanned += 1
        data = p.read_bytes()
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("cp1251", errors="replace")
        for m in CALL.finditer(masked(text)):
            calls[m.group(1)+"."+m.group(2)].append(
                {"file": p.relative_to(scripts).as_posix(), "line": text.count("\n", 0, m.start())+1})
    if not scanned:
        raise ValueError("No loose Lua scripts found")
    return {"script_count": scanned, "binding_name_count": len(exports),
            "calls": [{"call": k, "name_seen_in_cpp": k.rsplit(".", 1)[1] in exports,
                       "sites": v[:20], "occurrences": len(v)} for k,v in sorted(calls.items())],
            "scope": "Heuristic binding-name inventory; not namespace, signature, archive, or gameplay verification."}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("game_root", type=Path)
    p.add_argument("engine_root", type=Path)
    args = p.parse_args()
    print(json.dumps(inspect(args.game_root, args.engine_root), ensure_ascii=False, indent=2))
