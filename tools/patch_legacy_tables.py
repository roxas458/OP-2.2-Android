"""Resolve legacy OP-2.2 localization from indexed resources, without fabricated XML."""
import subprocess
import sys
from pathlib import Path

REVISION = "fe9205c557dcb36eac284a7c60b340b434dfd0b9"
RELATIVE = "ogsr_engine/xrGame/string_table.cpp"
ROOT = Path(__file__).resolve().parents[1]

HELPERS = r'''
#ifdef __ANDROID__
#include "op22_localization_text.hpp"
namespace {
struct LegacyTextDirectory
{
    LPCSTR alias;
    xr_string directory;
    xr_vector<xr_string> files;
    size_t matched{};
};
LegacyTextDirectory op22_text_directory{CONFIG_PATH, "text", {}, 0};

void op22_probe_text_parser()
{
    // Check the real embedded TinyXML on-device, without touching game files
    // or inserting synthetic translations into CStringTable.
    const auto test = [](const char* xml, const char* expected) {
        TiXmlDocument doc;
        doc.Parse(xml);
        const auto* root = doc.RootElement();
        const auto* entry = root ? root->FirstChildElement("string") : nullptr;
        return !doc.Error() && entry && op22_text::select(*entry, "rus") == expected;
    };
    const bool ascii = test("<string_table><string id=\"probe\"><text><!--probe-->ASCII</text></string></string_table>", "ASCII");
    const bool cp1251 = test("<?xml version=\"1.0\" encoding=\"windows-1251\"?><string_table><string id=\"probe\"><text>\xCF\xF0\xE8\xE2\xE5\xF2</text></string></string_table>",
        "\xCF\xF0\xE8\xE2\xE5\xF2");
    const bool utf8 = test("<?xml version=\"1.0\" encoding=\"UTF-8\"?><string_table><string id=\"probe\"><text>\xD0\x9F\xD1\x80\xD0\xB8\xD0\xB2\xD0\xB5\xD1\x82</text></string></string_table>",
        "\xD0\x9F\xD1\x80\xD0\xB8\xD0\xB2\xD0\xB5\xD1\x82");
    Msg("[OP22] TinyXML text probe: ASCII=%u CP1251=%u UTF8=%u", (u32)ascii, (u32)cp1251, (u32)utf8);
    const bool nested = test("<string_table><string id=\"probe\"><text><eng>other</eng><rus><![CDATA[legacy]]></rus></text></string></string_table>", "legacy");
    const bool tagged = test("<string_table><string id=\"probe\"><text lang=\"eng\">other</text><text lang=\"ru\">legacy</text></string></string_table>", "legacy");
    Msg("[OP22] TinyXML language probe: nested=%u tagged=%u", (u32)nested, (u32)tagged);
}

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
    op22_probe_text_parser();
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
    if (pData->m_StringTable.empty())
        Debug.fatal(DEBUG_INFO, "[OP22] No valid string table entries were loaded");
    const auto version = pData->m_StringTable.find(STRING_ID("version"));
    if (version == pData->m_StringTable.end() || !version->second ||
        !version->second.c_str()[0] || !xr_strcmp(version->second.c_str(), "version"))
    {
        if (legacy)
            Debug.fatal(DEBUG_INFO, "[OP22] Legacy localization lacks a real version entry; original data incomplete or incompatible");
        // When the entire configured list is present, preserve the original
        // engine's translate() fallback rather than introduce a new blocker.
        Msg("[OP22] Localization version entry missing from configured tables");
    }
    else
        Msg("[OP22] Required localization version entry loaded");
    Msg("[OP22] Loaded %u localization entries", (u32)pData->m_StringTable.size());
#else
''' + OLD_INIT + b'\n#endif'

OLD_LOAD = b'    bool xml_result = uiXml.Init(CONFIG_PATH, _s, xml_file_full);'
NEW_LOAD = br'''#ifdef __ANDROID__
    const bool xml_result = uiXml.Init(op22_text_directory.alias, op22_text_directory.directory.c_str(), xml_file_full);
#else
    const bool xml_result = uiXml.Init(CONFIG_PATH, _s, xml_file_full);
#endif'''

OLD_ENTRIES = b'''    int string_num = uiXml.GetNodesNum(uiXml.GetRoot(), "string");

    for (int i = 0; i < string_num; ++i)
    {
        LPCSTR string_name = uiXml.ReadAttrib(uiXml.GetRoot(), "string", i, "id", NULL);

        if (WriteErrorsToLog && pData->m_StringTable.contains(string_name))
            Msg("!![%s] duplicate string table id: [%s]", __FUNCTION__, string_name);

        LPCSTR string_text = uiXml.Read(uiXml.GetRoot(), "string:text", i, NULL);

        VERIFY3(string_text, "string table entry does not has a text", string_name);

        STRING_VALUE str_val = ParseLine(string_text, string_name, true);

        pData->m_StringTable[string_name] = str_val;
    }'''
NEW_ENTRIES = br'''#ifdef __ANDROID__
    const auto* root = uiXml.GetRoot() ? uiXml.GetRoot()->ToElement() : nullptr;
    if (!root || strcmp(root->Value(), "string_table"))
    {
        Msg("[OP22] XML is not a string_table: %s", xml_file_full);
        return;
    }
    u32 accepted = 0, missing_id = 0, missing_text = 0, duplicate = 0;
    for (const auto* entry = root->FirstChildElement("string"); entry;
         entry = entry->NextSiblingElement("string"))
    {
        const char* string_name = entry->Attribute("id");
        if (!string_name || !string_name[0])
        {
            ++missing_id;
            continue;
        }
        const auto string_text = op22_text::select(*entry, pData->m_sLanguage.c_str());
        if (!op22_text::nonblank(string_text))
        {
            ++missing_text;
            if (missing_text <= 3)
            {
                const auto* first = entry->FirstChildElement();
                const auto* nested = first ? first->FirstChildElement() : nullptr;
                const char* declared = first ? op22_text::language_of(*first) : nullptr;
                u32 text_nodes = 0, element_nodes = 0, other_nodes = 0;
                if (first)
                    for (const auto* child = first->FirstChild(); child; child = child->NextSibling())
                    {
                        if (child->ToText()) ++text_nodes;
                        else if (child->ToElement()) ++element_nodes;
                        else ++other_nodes;
                    }
                Msg("[OP22] Missing localization text in %s id=%s first_tag=%s nested_tag=%s declared_lang=%s text_nodes=%u elements=%u other=%u",
                    xml_file_full, string_name, first ? first->Value() : "(none)",
                    nested ? nested->Value() : "(none)", declared ? declared : "(none)",
                    text_nodes, element_nodes, other_nodes);
            }
            continue;
        }
        if (pData->m_StringTable.contains(string_name))
            ++duplicate;
        STRING_VALUE str_val = ParseLine(string_text.c_str(), string_name, true);
        pData->m_StringTable[string_name] = str_val;
        ++accepted;
    }
    Msg("[OP22] Localization table %s: accepted=%u missing_id=%u missing_text=%u duplicates=%u",
        xml_file_full, accepted, missing_id, missing_text, duplicate);
#else
''' + OLD_ENTRIES + b'\n#endif'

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
    if HELPERS.encode() in data and NEW_INIT in data and NEW_LOAD in data and NEW_ENTRIES in data and NEW_PLACEHOLDER in data:
        return data
    anchor = b'extern const xr_token* GetLanguagesToken();'
    for old, new in ((anchor, anchor + HELPERS.encode()), (OLD_INIT, NEW_INIT),
                     (OLD_LOAD, NEW_LOAD), (OLD_ENTRIES, NEW_ENTRIES), (OLD_PLACEHOLDER, NEW_PLACEHOLDER)):
        if data.count(old) != 1:
            raise ValueError("Unexpected string_table.cpp anchor")
        data = data.replace(old, new, 1)
    return data

def main():
    root = Path(sys.argv[1])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    path = root / RELATIVE
    data = adapt(path.read_bytes())
    (path.parent / "op22_localization_text.hpp").write_bytes((ROOT / "native/compat/localization_text.hpp").read_bytes())
    path.write_bytes(data)
    print("OP-2.2 legacy localization index compatibility enabled")

if __name__ == "__main__":
    main()
