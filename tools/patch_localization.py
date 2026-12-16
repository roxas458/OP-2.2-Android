"""Revision-checked Android localization overlay. Never suppress missing XML errors."""
import subprocess
import sys
from pathlib import Path

REVISION = "fe9205c557dcb36eac284a7c60b340b434dfd0b9"

def replace_once(data, old, new):
    if data.count(new) == 1:
        return data
    if data.count(old) != 1:
        raise ValueError("Unexpected upstream localization source")
    return data.replace(old, new, 1)

def adapt_console(data):
    data = replace_once(data,
        b'const char* str = pSettings->r_string("string_table", "language");',
        b'''const char* str = pSettings->line_exist("string_table", "language")
            ? pSettings->r_string("string_table", "language") : nullptr;
#ifdef __ANDROID__
        if (!str || !str[0])
            str = "rus";
#else
        if (!str)
            str = "";
#endif''')
    return replace_once(data,
        b'        LanguagesToken.emplace_back();\n        tokens = LanguagesToken.data();',
        b'''#ifdef __ANDROID__
        if (LanguagesToken.empty())
        {
            auto& fallback = LanguagesToken.emplace_back();
            fallback.id = 0;
            fallback.name = xr_strdup("rus");
            LanguageID = 0;
            Msg("[OP22] Empty language list: using Russian fallback");
        }
#endif
        LanguagesToken.emplace_back();
        tokens = LanguagesToken.data();''')

def adapt_table(data):
    data = replace_once(data,
        b'void CStringTable::SetLanguage() { pData->m_sLanguage = GetLanguagesToken()->name; }',
        b'''void CStringTable::SetLanguage()
{
    const char* language = GetLanguagesToken()->name;
#ifdef __ANDROID__
    if (!language || !language[0])
        language = "rus";
    if (!xr_strcmp(language, "ru") || !xr_strcmp(language, "rus"))
    {
        // OP-2.2 legacy archives normally use text/rus; probe the registry
        // rather than the loose filesystem so packed resources are included.
        string_path probe;
        strconcat(sizeof(probe), probe, STRING_TABLE_PATH, "\\\\rus\\\\articles.xml");
        if (FS.exist(CONFIG_PATH, probe))
            language = "rus";
        else
        {
            strconcat(sizeof(probe), probe, STRING_TABLE_PATH, "\\\\ru\\\\articles.xml");
            if (FS.exist(CONFIG_PATH, probe))
                language = "ru";
        }
    }
    Msg("[OP22] String table language: %s", language);
#endif
    pData->m_sLanguage = language;
}''')
    return replace_once(data,
        b'    if (!strcmp(GetLanguagesToken()->name, pData->m_sLanguage.c_str()))',
        b'''    const char* selected = GetLanguagesToken()->name;
    if (selected && pData->m_sLanguage.c_str() &&
        !strcmp(selected, pData->m_sLanguage.c_str()))''')

def main():
    root = Path(sys.argv[1])
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    if revision != REVISION:
        raise ValueError("Unexpected OGSR revision")
    for relative, adapt in (("ogsr_engine/xrGame/console_commands.cpp", adapt_console),
                            ("ogsr_engine/xrGame/string_table.cpp", adapt_table)):
        p = root / relative
        before = p.read_bytes()
        after = adapt(before)
        if after != before:
            p.write_bytes(after)
    print("OP-2.2 Android localization overlay applied; original XML remains required.")

if __name__ == "__main__":
    main()
