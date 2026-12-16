"""Add alias-aware XML includes and bounded recursion for legacy Android data."""
import subprocess
import sys
from pathlib import Path
from patch_localization import replace_once, REVISION

ROOT = Path(__file__).resolve().parents[1]
RELATIVE = "ogsr_engine/xrCore/XML_Parser/xrXMLParser.cpp"
ANCHOR = b"    xr_string str;\n\n    const auto loadFile = [&](LPCSTR file_name) {"
ANDROID_PARSE = br'''#ifdef __ANDROID__
    // Canonical full virtual names detect cycles, including aliases and case.
    string_path current{};
    FS.update_path(current, path, current_xml_filename);
    static thread_local std::vector<std::string> chain;
    if (chain.size() >= 64 || std::find(chain.begin(), chain.end(), current) != chain.end())
    {
        Debug.fatal(DEBUG_INFO, "[OP22] XML include cycle/depth limit: %s", current);
        return;
    }
    chain.emplace_back(current);
    struct PopChain { std::vector<std::string>& value; ~PopChain() { value.pop_back(); } } pop{chain};

    xr_string line;
    while (!F->eof())
    {
        F->r_string(line);
        const auto first = line.find_first_not_of(" \t");
        if (first == xr_string::npos || line.compare(first, 8, "#include") != 0 ||
            (line.size() > first + 8 && line[first + 8] != ' ' && line[first + 8] != '\t' && line[first + 8] != '"'))
        {
            W.w_string(line.c_str());
            continue;
        }
        string256 include{};
        if (!_GetItem(line.c_str() + first, 1, include, '"') || !include[0])
        {
            Debug.fatal(DEBUG_INFO, "[OP22] Invalid XML include in %s", current);
            return;
        }

        const auto paths = op22_xml::candidates(current_xml_filename, include, !strcmp(path, "$game_data$"));
        bool loaded = false;
        const bool wildcard = strchr(include, '*') != nullptr || strchr(include, '?') != nullptr;
        const auto read_file = [&](const std::string& relative) -> bool {
            std::string resolved = relative;
            // Keep the existing widescreen UI filename selection where applicable.
            auto ui = resolved.find("ui\\");
            if (ui == 0 || (ui != std::string::npos && resolved[ui - 1] == '\\'))
            {
                const auto variant = xml->correct_file_name("ui", resolved.c_str() + ui + 3);
                const std::string alternate = resolved.substr(0, ui + 3) + variant.c_str();
                if (FS.exist(path, alternate.c_str()))
                    resolved = alternate;
            }
            IReader* reader = FS.r_open(path, resolved.c_str());
            if (!reader) return false;
            reader->skip_bom(resolved.c_str());
            ParseFile(path, W, reader, xml, resolved.c_str());
            FS.r_close(reader);
            return true;
        };
        for (const auto& candidate : paths)
        {
            if (!wildcard)
                loaded = read_file(candidate);
            else
            {
                string_path full{};
                FS.update_path(full, path, candidate.c_str());
                std::string mask(full);
                const auto wild = mask.find_first_of("*?");
                const auto slash = mask.rfind('\\', wild);
                if (slash == std::string::npos) continue;
                const auto prefix = mask.substr(0, slash + 1);
                string_path base{};
                FS.update_path(base, path, "");
                xr_vector<LPCSTR> matches;
                FS.file_find_prefix(prefix.c_str(), matches);
                for (LPCSTR file : matches)
                {
                    if (!strcmp(file, current) || !pattern_match(file, mask.c_str()))
                        continue;
                    const size_t length = strlen(file);
                    if (length <= 4 || strcmp(file + length - 4, ".xml"))
                        continue;
                    if (strncmp(file, base, strlen(base))) continue;
                    loaded = read_file(std::string(file + strlen(base))) || loaded;
                }
            }
            if (loaded) break;
        }
        if (!loaded)
        {
            if (wildcard && !paths.empty())
                Msg("[OP22] No XML wildcard matches in %s: %s", current, include);
            else
            {
                Debug.fatal(DEBUG_INFO, "[OP22] Missing or invalid XML include in %s: %s", current, include);
                return;
            }
        }
    }
#else
'''

def adapt(data):
    data = replace_once(data, b'#include "xrXMLParser.h"',
                        b'#include "xrXMLParser.h"\n#ifdef __ANDROID__\n#include "op22_xml_paths.hpp"\n#endif')
    data = replace_once(data, ANCHOR, ANDROID_PARSE + ANCHOR)
    end = b'\n}\n\nbool CXml::Load(LPCSTR path_alias, LPCSTR path, LPCSTR _xml_filename, bool fatal)'
    return replace_once(data, end, b'\n#endif' + end)

def main():
    root = Path(sys.argv[1])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    source = root / RELATIVE
    data = adapt(source.read_bytes())
    (source.parent / "op22_xml_paths.hpp").write_bytes((ROOT / "native/compat/xml_paths.hpp").read_bytes())
    source.write_bytes(data)
    print("Android XML include compatibility: VFS aliases, relative paths and recursion guard")

if __name__ == "__main__":
    main()
