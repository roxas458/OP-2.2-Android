"""Analyze an Android startup log without requiring a new APK or a device."""
import argparse
import json
import re
from pathlib import Path

def inspect(text):
    # Aggregate old per-record errors and new bounded per-table summaries.
    old_missing = {}
    for name in re.findall(r"\[OP22\] Invalid localization entry in (.*?) at index \d+", text):
        old_missing[name] = old_missing.get(name, 0) + 1
    tables = [{"table": name, "accepted": int(ok), "missing_id": int(ids),
               "missing_text": int(missing), "duplicates": int(dup)}
              for name, ok, ids, missing, dup in re.findall(
                  r"\[OP22\] Localization table (.*?): accepted=(\d+) missing_id=(\d+) missing_text=(\d+) duplicates=(\d+)", text)]
    probes = [{"ascii": bool(int(a)), "cp1251": bool(int(c)), "utf8": bool(int(u))}
              for a, c, u in re.findall(r"TinyXML text probe: ASCII=([01]) CP1251=([01]) UTF8=([01])", text)]
    language_probes = [{"nested": bool(int(n)), "tagged": bool(int(t))}
                       for n, t in re.findall(r"TinyXML language probe: nested=([01]) tagged=([01])", text)]
    return {
        "archive_count": len(re.findall(r"Found base arch:", text)),
        "indexed_files": [int(n) for n in re.findall(r"FS: (\d+) files cached", text)],
        "shader_loads": text.count("Shader loaded successfully:"),
        "languages": re.findall(r"String table language: (\S+)", text),
        "localization_probes": re.findall(r"\[OP22\] Localization probe ([^\n\r]+)", text),
        "legacy_rejected_text_count": sum(old_missing.values()),
        "legacy_rejected_tables": old_missing,
        "localization_table_stats": tables,
        "tinyxml_text_probes": probes,
        "tinyxml_language_probes": language_probes,
        "localization_version_loaded": "[OP22] Required localization version entry loaded" in text,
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
