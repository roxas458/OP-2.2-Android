"""Analyze an Android startup log without requiring a new APK or a device."""
import argparse
import json
import re
from pathlib import Path

def inspect(text):
    return {
        "archive_count": len(re.findall(r"Found base arch:", text)),
        "indexed_files": [int(n) for n in re.findall(r"FS: (\d+) files cached", text)],
        "shader_loads": text.count("Shader loaded successfully:"),
        "languages": re.findall(r"String table language: (\S+)", text),
        "localization_probes": re.findall(r"\[OP22\] Localization probe ([^\n\r]+)", text),
        "missing_tables": re.findall(r"\[OP22\] Configured table absent: ([^\n\r]+)", text),
        "localization_entries": [int(n) for n in re.findall(r"\[OP22\] Loaded (\d+) localization entries", text)],
        "unsupported_actions": sorted(set(re.findall(r"action_name \[([^\]]+)\]", text))),
        "unknown_commands": sorted(set(re.findall(r"Unknown command: ([^\r\n]+)", text))),
        "fatal_descriptions": re.findall(r"\[error\]Description\s*:\s*([^\r\n]+)", text),
        "lua_initialized": "[lua vm]" in text,
        "vulkan_device_created": "DevRender::Create OK" in text,
        "main_menu_verified": False,
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect(args.log.read_text(errors="replace")), indent=2, ensure_ascii=False))
