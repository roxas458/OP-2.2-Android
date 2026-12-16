"""Temporary real-engine menu bridge when the pinned OGSR RML document is missing."""
import subprocess
import sys
from pathlib import Path
from patch_localization import replace_once, REVISION

ROOT = Path(__file__).resolve().parents[1]
RELATIVE = "ogsr_engine/xrGame/ui_rml_menu.cpp"
OLD = b'    s_menu = BuildDocument("main_menu.rml");\n    if (!s_menu)'
NEW = br'''    s_menu = BuildDocument("main_menu.rml");
#ifdef __ANDROID__
    if (!s_menu)
    {
        // This is a clearly marked startup bridge, not a reconstruction of OP-2.2 UI.
        // Reuse the engine's existing event wiring and gameplay commands below.
        Msg("[OP22] Original RML menu unavailable; trying compatibility document");
        s_menu = Context()->LoadDocumentFromMemory(op22_compat_menu);
        if (s_menu)
        {
            xr_delete(s_video);
            s_video_name.clear();
            s_menu->Show();
            Msg("[OP22] Compatibility menu document loaded");
        }
    }
#endif
    if (!s_menu)'''
def adapt(data):
    data = replace_once(data, b'#include "ui_rml.h"',
                        b'#include "ui_rml.h"\n#ifdef __ANDROID__\n#include "op22_compat_menu.hpp"\n#endif')
    return replace_once(data, OLD, NEW)

def make_header(markup):
    if b')OP22RML"' in markup:
        raise ValueError("Invalid raw string delimiter")
    return b'#pragma once\nstatic constexpr const char op22_compat_menu[] = R"OP22RML(' + markup + b')OP22RML";\n'

def main():
    root = Path(sys.argv[1])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    source = root / RELATIVE
    data = adapt(source.read_bytes())
    (source.parent / "op22_compat_menu.hpp").write_bytes(make_header((ROOT / "native/compat/legacy_menu.rml").read_bytes()))
    source.write_bytes(data)
    print("Android compatibility menu bridge enabled; original menu is preferred")

if __name__ == "__main__":
    main()
