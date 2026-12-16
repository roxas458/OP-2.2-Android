"""Resolve legacy OP-2.2 localization from indexed resources, without fabricated XML."""
import subprocess
import sys
from pathlib import Path

REVISION = "fe9205c557dcb36eac284a7c60b340b434dfd0b9"
RELATIVE = "ogsr_engine/xrGame/string_table.cpp"

HELPERS = r'''
#ifdef __ANDROID__
namespace {
struct LegacyTextDirectory
{
    LPCSTR alias;
    xr_string directory;
    xr_vector<xr_string> files;
    size_t matched{};
};
LegacyTextDirectory op22_text_directory{CONFIG_PATH, "text", {}, 0};

xr_vector<xr_string> op22_list_xml(LPCSTR alias, const xr_string& dir)
{
    xr_vector<xr_string> result;
    if (!FS.path_exist(alias))
        return result;
    string_path prefix{};
    const xr_string relative = dir + "\\";
    FS.update_path(prefix, alias, relative.c_str());
    xr_vector<LPCSTR> entries;
    FS.file_find_prefix(prefix, entries);
    const size_t prefix_size = strlen(prefix);
    for (LPCSTR entry : entries)
    {
        const char* name = entry + prefix_size;
        const size_t length = strlen(name);
        if (length <= 4 || strchr(name, '\\') || strchr(name, '/') ||
            strcmp(name + length - 4, ".xml"))
            continue;
        result.emplace_back(name, length - 4);
    }
    return result;
}

bool op22_contains(const xr_vector<xr_string>& files, const xr_string& name)
{
    for (const auto& file : files)
        if (!xr_strcmp(file.c_str(), name.c_str()))
            return true;
    return false;
}

LegacyTextDirectory op22_select_text(LPCSTR language, const xr_vector<xr_string>& requested)
{
    xr_vector<xr_string> languages;
    languages.emplace_back(language);
    if (!xr_strcmp(language, "rus") || !xr_strcmp(language, "ru"))
    {
        if (!op22_contains(languages, "rus")) languages.emplace_back("rus");
        if (!op22_contains(languages, "ru")) languages.emplace_back("ru");
        languages.emplace_back("russian");
    }
    LegacyTextDirectory best{CONFIG_PATH, "text", {}, 0};
    const auto consider = [&](LPCSTR alias, const xr_string& directory) {
        auto files = op22_list_xml(alias, directory);
        size_t matches = 0;
        for (const auto& item : requested)
            if (op22_contains(files, item)) ++matches;
        Msg("[OP22] Localization probe %s %s: %u XML, %u configured matches",
            alias, directory.c_str(), (u32)files.size(), (u32)matches);
        if (files.empty())
            return;
        if (best.files.empty() || matches > best.matched)
            best = LegacyTextDirectory{alias, directory, std::move(files), matches};
    };
    for (const auto& lang : languages)
    {
        consider(CONFIG_PATH, xr_string("text\\") + lang);
        consider(GAMEDATA_PATH, xr_string("config\\text\\") + lang);
        consider(GAMEDATA_PATH, xr_string("configs\\text\\") + lang);
    }
    // Some legacy distributions place localized tables directly in text.
    consider(CONFIG_PATH, "text");
    return best;
}
}
#endif
'''

OLD_INIT = b'''    LPCSTR S = pSettings->r_string("string_table", "files");
    if (S && S[0])
    {
        string128 xml_file;
        int count = _GetItemCount(S);
        for (int it = 0; it < count; ++it)
        {
            _GetItem(S, it, xml_file);
            Load(xml_file);
        }
    }

    if (pSettings->section_exist("string_table_files"))
    {
        CInifile::Sect& files = pSettings->r_section("string_table_files");
        for (const auto& i : files.Ordered_Data)
            Load(i.first.c_str());
    }'''

NEW_INIT = br'''#ifdef __ANDROID__
    xr_vector<xr_string> requested;
    const auto add_requested = [&](LPCSTR name) {
        if (!name || !name[0]) return;
        xr_string clean = name;
        if (clean.size() > 4 && !strcmp(clean.c_str() + clean.size() - 4, ".xml"))
            clean.resize(clean.size() - 4);
        if (!op22_contains(requested, clean)) requested.push_back(clean);
    };
    if (pSettings->section_exist("string_table") &&
        pSettings->line_exist("string_table", "files"))
    {
        LPCSTR list = pSettings->r_string("string_table", "files");
        if (list && list[0])
        {
            string128 name{};
            for (int i = 0, count = _GetItemCount(list); i < count; ++i)
            {
                _GetItem(list, i, name);
                add_requested(name);
            }
        }
    }
    if (pSettings->section_exist("string_table_files"))
        for (const auto& entry : pSettings->r_section("string_table_files").Ordered_Data)
            add_requested(entry.first.c_str());
    op22_text_directory = op22_select_text(pData->m_sLanguage.c_str(), requested);
    if (op22_text_directory.files.empty())
        Debug.fatal(DEBUG_INFO, "[OP22] No indexed localization XML found; check original archives and $game_config$");
    const bool legacy = requested.empty() || op22_text_directory.matched != requested.size();
    Msg("[OP22] Selected localization %s %s; legacy discovery=%u",
        op22_text_directory.alias, op22_text_directory.directory.c_str(), (u32)legacy);
    // In recovery mode read additional real files first; declared files retain
    // their configured precedence when IDs appear more than once.
    if (legacy)
        for (const auto& name : op22_text_directory.files)
            if (!op22_contains(requested, name))
                Load(name.c_str());
    for (const auto& name : requested)
    {
        if (op22_contains(op22_text_directory.files, name))
            Load(name.c_str());
        else
            Msg("[OP22] Configured table absent: %s.xml", name.c_str());
    }
    if (legacy)
    {
        const auto version = pData->m_StringTable.find(STRING_ID("version"));
        if (version == pData->m_StringTable.end() || !version->second ||
            !version->second.c_str()[0] || !xr_strcmp(version->second.c_str(), "version"))
            Debug.fatal(DEBUG_INFO, "[OP22] Legacy localization lacks a real version entry; original data incomplete or incompatible");
    }
    if (pData->m_StringTable.empty())
        Debug.fatal(DEBUG_INFO, "[OP22] No valid string table entries were loaded");
    Msg("[OP22] Loaded %u localization entries", (u32)pData->m_StringTable.size());
#else
''' + OLD_INIT + b'\n#endif'

OLD_LOAD = b'    bool xml_result = uiXml.Init(CONFIG_PATH, _s, xml_file_full);'
NEW_LOAD = br'''#ifdef __ANDROID__
    const bool xml_result = uiXml.Init(op22_text_directory.alias, op22_text_directory.directory.c_str(), xml_file_full);
#else
    const bool xml_result = uiXml.Init(CONFIG_PATH, _s, xml_file_full);
#endif'''

OLD_NODES = b'    int string_num = uiXml.GetNodesNum(uiXml.GetRoot(), "string");'
NEW_NODES = br'''#ifdef __ANDROID__
    if (!uiXml.GetRoot() || strcmp(uiXml.GetRoot()->Value(), "string_table"))
    {
        Msg("[OP22] XML is not a string_table: %s", xml_file_full);
        return;
    }
#endif
    int string_num = uiXml.GetNodesNum(uiXml.GetRoot(), "string");'''

OLD_ID = b'        LPCSTR string_name = uiXml.ReadAttrib(uiXml.GetRoot(), "string", i, "id", NULL);'
NEW_ID = br'''        LPCSTR string_name = uiXml.ReadAttrib(uiXml.GetRoot(), "string", i, "id", NULL);
#ifdef __ANDROID__
        if (!string_name || !string_name[0])
        {
            Msg("[OP22] Invalid localization ID in %s at index %d", xml_file_full, i);
            continue;
        }
#endif'''

OLD_TEXT = b'        VERIFY3(string_text, "string table entry does not has a text", string_name);'
NEW_TEXT = br'''#ifdef __ANDROID__
        if (!string_name || !string_name[0] || !string_text)
        {
            Msg("[OP22] Invalid localization entry in %s at index %d", xml_file_full, i);
            continue;
        }
#endif
        VERIFY3(string_text, "string table entry does not has a text", string_name);'''

OLD_PLACEHOLDER = br'''        res.append(str + k, b - str - k);
        const char* e = strstr(b + LEN, "$$");

        int len = (int)(e - b - LEN);'''
NEW_PLACEHOLDER = br'''        const char* e = strstr(b + LEN, "$$");
#ifdef __ANDROID__
        if (!e || e - b - LEN >= sizeof(srcbuff))
        {
            Msg("[OP22] Invalid action placeholder in localization: %s", skey ? skey : "");
            break; // retain the original text via the final append
        }
#endif
        res.append(str + k, b - str - k);
        int len = (int)(e - b - LEN);'''

def adapt(data):
    if HELPERS.encode() in data and NEW_INIT in data and NEW_LOAD in data and NEW_NODES in data and NEW_ID in data and NEW_TEXT in data and NEW_PLACEHOLDER in data:
        return data
    anchor = b'extern const xr_token* GetLanguagesToken();'
    for old, new in ((anchor, anchor + HELPERS.encode()), (OLD_INIT, NEW_INIT),
                     (OLD_LOAD, NEW_LOAD), (OLD_NODES, NEW_NODES), (OLD_ID, NEW_ID), (OLD_TEXT, NEW_TEXT), (OLD_PLACEHOLDER, NEW_PLACEHOLDER)):
        if data.count(old) != 1:
            raise ValueError("Unexpected string_table.cpp anchor")
        data = data.replace(old, new, 1)
    return data

def main():
    root = Path(sys.argv[1])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    path = root / RELATIVE
    path.write_bytes(adapt(path.read_bytes()))
    print("OP-2.2 legacy localization index compatibility enabled")

if __name__ == "__main__":
    main()
