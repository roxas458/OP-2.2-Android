"""Provide a temporary inventory document backed by actual engine inventory lists."""
from pathlib import Path
import subprocess
import sys
from patch_localization import replace_once, REVISION

ROOT = Path(__file__).resolve().parents[1]
RELATIVE = "ogsr_engine/xrGame/ui_rml.cpp"
OLD = b"    Rml::ElementDocument* doc = s_context->LoadDocument(path.c_str());\n    if (!doc)"
NEW = br'''    Rml::ElementDocument* doc = s_context->LoadDocument(path.c_str());
#ifdef __ANDROID__
    if (!doc && !strcmp(leaf, "inventory.rml"))
    {
        Msg("[OP22] Original inventory document unavailable; trying compatibility layout");
        doc = s_context->LoadDocumentFromMemory(op22_compat_inventory, path.c_str());
    }
#endif
    if (!doc)'''
def adapt(data):
    data = replace_once(data, b'#include "ui_rml.h"',
        b'#include "ui_rml.h"\n#ifdef __ANDROID__\n#include "op22_compat_inventory.hpp"\n#endif')
    return replace_once(data, OLD, NEW)

def make_header(markup):
    if b')OP22INV"' in markup:
        raise ValueError("Invalid raw string delimiter")
    return b'#pragma once\nstatic constexpr const char op22_compat_inventory[] = R"OP22INV(' + markup + b')OP22INV";\n'

def main():
    root = Path(sys.argv[1])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    source = root / RELATIVE
    data = adapt(source.read_bytes())
    (source.parent / "op22_compat_inventory.hpp").write_bytes(make_header((ROOT / "native/compat/legacy_inventory.rml").read_bytes()))
    source.write_bytes(data)
    print("Android inventory compatibility layout enabled; original RML preferred")

if __name__ == "__main__":
    main()
