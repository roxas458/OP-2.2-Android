"""Conservative Android startup defaults and level/UI lifecycle diagnostics.

All anchors target the pinned OGSR revision. Existing user/config presets can
override the defaults; measured device performance is not claimed.
"""
from pathlib import Path
import subprocess
import sys
from patch_localization import replace_once, REVISION

def android_default(line, value):
    name, rest = line.split(b"=", 1)
    return b"#ifdef __ANDROID__\n" + name + b"= " + str(value).encode() + b";\n#else\n" + line + b"\n#endif"

PATCHES = {
    "ogsr_engine/Layers/xrRenderVulkan/vk_console_min.cpp": [
        (line, android_default(line, value)) for line, value in (
            (b"int ps_r_tex_residency_threads = 8;", 2),
            (b"int ps_r_tex_repack_threads = 4;", 2),
            (b"int ps_r_tex_prefetch_mb = 1024;", 256),
            (b"int ps_r_txstream_loadcap  = 0;", 1024),
        )
    ],
    "ogsr_engine/xrGame/ui_rml_inv.cpp": [
        (b"CInventory* actor_inventory()\n{\n    auto owner = smart_cast<CInventoryOwner*>(Level().CurrentEntity());",
         b"CInventory* actor_inventory()\n{\n    if (!g_pGameLevel) return nullptr;\n    auto owner = smart_cast<CInventoryOwner*>(Level().CurrentEntity());"),
        (b"    s_inv_stamp = actor_inventory()->ModifyFrame();",
         br'''    if (auto* inventory = actor_inventory())
        s_inv_stamp = inventory->ModifyFrame();
    else
    {
        Msg("[OP22] Inventory owner disappeared during UI creation");
        close_doc();
        return false;
    }'''),
    ],
    "ogsr_engine/xrGame/Level_network_start_client.cpp": [
        (b'        R_ASSERT2(Load(level_id), "Loading failed.");',
         br'''        Msg("[OP22] Level load begin: %s (%d)", level_name, level_id);
        R_ASSERT2(Load(level_id), "Loading failed.");
        Msg("[OP22] Level load returned: %s", level_name);'''),
        (b"        HUD().Load();",
         b'        Msg("[OP22] HUD resource load begin");\n        HUD().Load();\n        Msg("[OP22] HUD resource load returned");'),
        (b"        LL_CheckTextures();",
         b'        LL_CheckTextures();\n        Msg("[OP22] Deferred texture load and texture checks returned");'),
        (b"        net_start_result_total = TRUE;",
         b'        net_start_result_total = TRUE;\n        Msg("[OP22] Client synchronisation stage reached; gameplay still requires validation");'),
    ],
}

def adapt(data, patches):
    for old, new in patches:
        data = replace_once(data, old, new)
    return data

def main():
    root = Path(sys.argv[1])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    # Validate all patches before changing any files.
    pending = []
    for path, patches in PATCHES.items():
        p = root / path
        pending.append((p, adapt(p.read_bytes(), patches)))
    for p, data in pending:
        p.write_bytes(data)
    print("Android runtime defaults, inventory guards and level diagnostics enabled")

if __name__ == "__main__":
    main()
