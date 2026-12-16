"""Android compatibility for legacy configuration scripts, without modifying original assets."""
import subprocess
import sys
from pathlib import Path

REVISION = "fe9205c557dcb36eac284a7c60b340b434dfd0b9"
RELATIVE = "ogsr_engine/xr_3da/xr_ioc_cmd.cpp"
OLD = b"            if (allow(p))\n                Console->Execute(p);"
NEW = br'''#ifdef __ANDROID__
            // Legacy OP-2.2 DX renderer commands do not configure Vulkan.
            // Filter only the observed obsolete commands in the default preset.
            if (strstr(cfg_full_name, "rspec_default.ltx"))
            {
                static const char* obsolete[] = {
                    "r1_dlights", "r1_dlights_clip", "r1_glows_per_frame",
                    "r1_tf_mipbias", "r2_ls_squality", "r2_sun",
                    "r2_sun_details", "r2_slight_fade", "r2_tf_mipbias", "r__supersample"
                };
                bool legacy = false;
                for (const char* command : obsolete)
                {
                    const auto n = strlen(command);
                    if (!strncmp(p, command, n) && (!p[n] || p[n] == ' ' || p[n] == '\t'))
                    {
                        Msg("[OP22] Legacy DX preset command ignored: %s", command);
                        legacy = true;
                        break;
                    }
                }
                if (legacy)
                    continue;
            }
            // Clamp only a well-formed legacy integer to the supported sound range.
            if (!strncmp(p, "snd_targets", 11) && (p[11] == ' ' || p[11] == '\t'))
            {
                int value = 0;
                char extra = 0;
                if (sscanf(p + 11, "%d %c", &value, &extra) == 1 && (value < 128 || value > 1024))
                {
                    Msg("[OP22] Legacy snd_targets adjusted to supported range");
                    const char* adjusted = value < 128 ? "snd_targets 128" : "snd_targets 1024";
                    if (allow(adjusted))
                        Console->Execute(adjusted);
                    continue;
                }
            }
#endif
            if (allow(p))
                Console->Execute(p);'''

def adapt(data):
    if data.count(NEW) == 1:
        return data
    if data.count(OLD) != 1:
        raise ValueError("Unexpected config loader source")
    return data.replace(OLD, NEW, 1)

def main():
    root = Path(sys.argv[1])
    if subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip() != REVISION:
        raise ValueError("Unexpected OGSR revision")
    path = root / RELATIVE
    before = path.read_bytes()
    after = adapt(before)
    if after != before:
        path.write_bytes(after)
    print("Android legacy preset compatibility enabled; unsupported input actions are not remapped.")

if __name__ == "__main__":
    main()
