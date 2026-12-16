"""Read existing RML and RCSS through X-Ray's indexed virtual filesystem on Android."""
import subprocess
import sys
from pathlib import Path
from patch_localization import replace_once, REVISION

RELATIVE = "ogsr_engine/xrGame/ui_rml.cpp"
ANCHOR = b"    Rml::SetSystemInterface(s_system);"
INTERFACE = br'''#ifdef __ANDROID__
namespace {
class OP22RmlFiles final : public Rml::FileInterface
{
public:
    Rml::FileHandle Open(const Rml::String& source) override
    {
        if (!FS.path_exist("$game_config$")) return 0;
        string_path root{};
        FS.update_path(root, "$game_config$", "ui_rml\\");
        std::string path(source.c_str());
        std::replace(path.begin(), path.end(), '/', '\\');
        std::string prefix(root);
        std::replace(prefix.begin(), prefix.end(), '/', '\\');
        const auto lower = [](std::string& value) {
            for (char& c : value)
                if (c >= 'A' && c <= 'Z') c = char(c - 'A' + 'a');
        };
        lower(path);
        lower(prefix);
        if (path.compare(0, prefix.size(), prefix) != 0)
            return 0;
        const auto relative = op22_xml::normalize(path.substr(prefix.size()));
        if (relative.empty()) return 0;
        const auto dot = relative.find_last_of('.');
        if (dot == std::string::npos) return 0;
        const auto ext = relative.substr(dot);
        if (ext != ".rml" && ext != ".rcss") return 0;
        const auto full = prefix + relative;
        if (!FS.exist(full.c_str())) return 0;
        IReader* reader = FS.r_open(full.c_str());
        if (!reader) return 0;
        if (reader->length() > 16u * 1024u * 1024u)
        {
            FS.r_close(reader);
            Msg("[OP22] Oversized RML resource rejected: %s", relative.c_str());
            return 0;
        }
        Msg("[OP22] RML resource opened through VFS: %s", relative.c_str());
        return reinterpret_cast<Rml::FileHandle>(reader);
    }
    void Close(Rml::FileHandle file) override
    {
        auto* reader = reinterpret_cast<IReader*>(file);
        if (reader) FS.r_close(reader);
    }
    size_t Read(void* buffer, size_t size, Rml::FileHandle file) override
    {
        auto* reader = reinterpret_cast<IReader*>(file);
        if (!reader || !buffer || !size) return 0;
        const size_t count = std::min(size, reader->elapsed());
        if (count) reader->r(buffer, count);
        return count;
    }
    bool Seek(Rml::FileHandle file, long offset, int origin) override
    {
        auto* reader = reinterpret_cast<IReader*>(file);
        if (!reader) return false;
        size_t base{};
        switch (origin)
        {
        case SEEK_SET: base = 0; break;
        case SEEK_CUR: base = reader->tell(); break;
        case SEEK_END: base = reader->length(); break;
        default: return false;
        }
        if (offset < 0)
        {
            const size_t distance = size_t(-(offset + 1)) + 1;
            if (distance > base) return false;
            reader->seek(base - distance);
        }
        else
        {
            const size_t distance = size_t(offset);
            if (distance > reader->length() - base) return false;
            reader->seek(base + distance);
        }
        return true;
    }
    size_t Tell(Rml::FileHandle file) override
    {
        auto* reader = reinterpret_cast<IReader*>(file);
        return reader ? reader->tell() : 0;
    }
    size_t Length(Rml::FileHandle file) override
    {
        auto* reader = reinterpret_cast<IReader*>(file);
        return reader ? reader->length() : 0;
    }
};
}
#endif
'''
OLD_INIT = b"bool UIRml::Init()\n{"
NEW_INIT = INTERFACE + OLD_INIT
NEW_REGISTER = br'''#ifdef __ANDROID__
    static OP22RmlFiles op22_rml_files;
    Rml::SetFileInterface(&op22_rml_files);
#endif
''' + ANCHOR

def adapt(data):
    data = replace_once(data, b'#include "ui_rml.h"',
        b'#include "ui_rml.h"\n#ifdef __ANDROID__\n#include <RmlUi/Core/FileInterface.h>\n#include "../xrCore/XML_Parser/op22_xml_paths.hpp"\n#endif')
    data = replace_once(data, OLD_INIT, NEW_INIT)
    return replace_once(data, ANCHOR, NEW_REGISTER)

def main():
    root = Path(sys.argv[1])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    source = root / RELATIVE
    if not (root / "ogsr_engine/xrCore/XML_Parser/op22_xml_paths.hpp").is_file():
        raise ValueError("Apply legacy XML overlay first")
    source.write_bytes(adapt(source.read_bytes()))
    print("RmlUi VFS file interface registered for Android UI documents")

if __name__ == "__main__":
    main()
