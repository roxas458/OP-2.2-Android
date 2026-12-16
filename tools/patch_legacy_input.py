"""Prevent invalid legacy control IDs from reaching the binding vector."""
from pathlib import Path
import subprocess
import sys

REVISION = "fe9205c557dcb36eac284a7c60b340b434dfd0b9"
RELATIVE = "ogsr_engine/xrGame/xr_level_controller.cpp"

PATCHES = [
    (b'        sscanf(args, "%s %s", action, key);',
     b'        sscanf(args, "%255s %255s", action, key);'),
    (b'int get_action_dik(EGameActions _action_id)\n{\n    _binding* pbinding = &g_key_bindings.at(_action_id);',
     b'int get_action_dik(EGameActions _action_id)\n{\n    if (static_cast<size_t>(_action_id) >= g_key_bindings.size()) return 0;\n    _binding* pbinding = &g_key_bindings.at(_action_id);'),
    (b'        int action_id = action_name_to_id(args);\n        _binding* pbinding = &g_key_bindings.at(action_id);',
     b'        int action_id = action_name_to_id(args);\n        if (static_cast<size_t>(action_id) >= g_key_bindings.size())\n        {\n            Msg("[OP22] Unsupported legacy unbind action: %s", args);\n            return;\n        }\n        _binding* pbinding = &g_key_bindings.at(action_id);'),
    (b'    if (action_id == kNOTBINDED)\n    {\n        Msg("!![%s] Action [%s] not found! Fix it or remove from text!", __FUNCTION__, _action);',
     b'    if (static_cast<size_t>(action_id) >= g_key_bindings.size())\n    {\n        Msg("!![%s] Action [%s] not found! Fix it or remove from text!", __FUNCTION__, _action);'),
]

def adapt(data):
    for old, new in PATCHES:
        if data.count(new) == 1:
            continue
        if data.count(old) != 1:
            raise ValueError("Unexpected legacy input source")
        data = data.replace(old, new, 1)
    return data

def main():
    root = Path(sys.argv[1])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    path = root / RELATIVE
    path.write_bytes(adapt(path.read_bytes()))
    print("Legacy binding guards enabled; unsupported gameplay actions remain unsupported.")

if __name__ == "__main__":
    main()
