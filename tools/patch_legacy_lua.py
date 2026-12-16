"""Index legacy .script files through the VFS and make required startup failures explicit."""
import subprocess
import sys
from pathlib import Path
from patch_localization import replace_once, REVISION

RELATIVE = "ogsr_engine/COMMON_AI/script_engine.cpp"
OLD_START = b"    process_file_if_exists(GlobalNamespace, false);"
NEW_START = br'''#ifdef __ANDROID__
    Msg("[OP22] Starting required Lua bootstrap: _G");
    if (!process_file_if_exists(GlobalNamespace, true))
        Debug.fatal(DEBUG_INFO, "[OP22] Required Lua bootstrap _g.script failed or is missing");
    Msg("[OP22] Lua bootstrap completed; registering original game classes");
#else
    process_file_if_exists(GlobalNamespace, false);
#endif'''
OLD_COLLECT = b"    if (!strlen(path))\n        return;\n    string_path fname;"
NEW_COLLECT = br'''    if (!strlen(path))
        return;
#ifdef __ANDROID__
    // Index already-resolved archive/loose entries; do not recurse by directory
    // names or assume the virtual folder entry itself exists.
    xr_vector<LPCSTR> entries;
    FS.file_find_prefix(path, entries);
    const auto root_length = strlen(path);
    for (LPCSTR full : entries)
    {
        const size_t length = strlen(full);
        if (length <= root_length + 7 || strcmp(full + length - 7, ".script"))
            continue;
        const char* relative = full + root_length;
        const char* leaf = ExtractFileName(full);
        if (!leaf || !leaf[0]) continue;
        const char* dot = strchr(leaf, '.');
        if (!dot || dot == leaf) continue;
        // Match the engine's first-dot namespace rule; prefer the exact
        // root-level module when nested folders contain the same basename.
        string_path key{};
        const size_t size = dot - leaf;
        if (size >= sizeof(key)) continue;
        memcpy(key, leaf, size);
        key[size] = 0;
        _strlwr_s(key);
        auto it = xray_scripts.find(key);
        if (it == xray_scripts.end())
            xray_scripts.emplace(key, full);
        else if (strcmp(it->second.c_str(), full))
        {
            const bool direct = !strchr(relative, '\\') && !strchr(relative, '/');
            const char* previous = it->second.c_str() + root_length;
            const bool old_direct = !strchr(previous, '\\') && !strchr(previous, '/');
            if (direct && !old_direct)
                it->second = full;
            Msg("[OP22] Duplicate script namespace %s; selected %s", key, it->second.c_str());
        }
    }
    Msg("[OP22] Indexed %u Lua script namespaces", (u32)xray_scripts.size());
    return;
#endif
    string_path fname;'''
OLD_LOAD = b"    if (!loaded)\n        return false;\n\n    int l_iErrorCode = lua_pcall(lua(), 0, 0, 0);"
NEW_LOAD = br'''    if (!loaded)
    {
#ifdef __ANDROID__
        Msg("[OP22] Lua module compilation failed: %s (%s)", caNameSpaceName, caScriptName);
#endif
        return false;
    }

    int l_iErrorCode = lua_pcall(lua(), 0, 0, 0);'''
OLD_REG = b'    result(const_cast<CObjectFactory*>(&object_factory()));'
NEW_REG = br'''    result(const_cast<CObjectFactory*>(&object_factory()));
#ifdef __ANDROID__
    Msg("[OP22] class_registrator.register returned");
#endif'''

def adapt(data):
    for old, new in ((OLD_START, NEW_START), (OLD_COLLECT, NEW_COLLECT),
                     (OLD_LOAD, NEW_LOAD), (OLD_REG, NEW_REG)):
        data = replace_once(data, old, new)
    return data

def main():
    root = Path(sys.argv[1])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    source = root / RELATIVE
    source.write_bytes(adapt(source.read_bytes()))
    print("Legacy Lua indexing and required bootstrap diagnostics enabled")

if __name__ == "__main__":
    main()
