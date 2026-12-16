import importlib.util
import json
import struct
import tempfile
import unittest
from pathlib import Path
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import patch_localization as loc
import patch_config as cfg
import stage_shaders as shaders
import check_apk
import inspect_assets

class CompatibilityTests(unittest.TestCase):
    def test_language_overlay_idempotent(self):
        before = (b'const char* str = pSettings->r_string("string_table", "language");\n'
                  b'        LanguagesToken.emplace_back();\n        tokens = LanguagesToken.data();')
        after = loc.adapt_console(before)
        self.assertIn(b'fallback.name = xr_strdup("rus")', after)
        self.assertEqual(loc.adapt_console(after), after)

    def test_table_overlay(self):
        before = (b'void CStringTable::SetLanguage() { pData->m_sLanguage = GetLanguagesToken()->name; }\n'
                  b'    if (!strcmp(GetLanguagesToken()->name, pData->m_sLanguage.c_str()))')
        after = loc.adapt_table(before)
        self.assertIn(b'FS.exist(CONFIG_PATH, probe)', after)
        self.assertIn(b'"\\\\rus\\\\articles.xml"', after)
        self.assertEqual(loc.adapt_table(after), after)

    def test_unexpected_overlay_fails(self):
        for adapt in (loc.adapt_console, loc.adapt_table, cfg.adapt):
            with self.assertRaises(ValueError):
                adapt(b"unexpected upstream")

    def test_config_overlay(self):
        after = cfg.adapt(cfg.OLD)
        self.assertIn(b"rspec_default.ltx", after)
        self.assertIn(b"snd_targets 128", after)
        self.assertEqual(cfg.adapt(after), after)

    def test_archive_suffixes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("gamedata.db_adata_0", "gamedata.dby_arms_look3", "gamedata.dbz_patch", "notes.txt"):
                (root / name).write_bytes(b"x")
            names = {x["name"] for x in inspect_assets.inspect(root)["archive_candidates"]}
            self.assertEqual(names, {"gamedata.db_adata_0", "gamedata.dby_arms_look3", "gamedata.dbz_patch"})

    def test_shader_pack_and_apk_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "src"
            source.mkdir()
            out = root / "out"
            # Header-shaped fixtures only; not executable or real shaders.
            data = struct.pack("<5I", 0x07230203, 0x10000, 0, 1, 0)
            for name in shaders.REQUIRED:
                (source / name).write_bytes(data)
            shaders.stage(source, out)
            pack = out / "op22/shaders"
            self.assertEqual(set(json.loads((pack / "manifest.json").read_text())["sha256"]), shaders.REQUIRED)
            apk = root / "test.apk"
            with zipfile.ZipFile(apk, "w") as z:
                for name in ("libmain.so", "libSDL2.so", "libc++_shared.so", "libop22_platform.so"):
                    z.writestr("lib/arm64-v8a/" + name, b"fixture")
                for p in pack.iterdir():
                    z.write(p, "assets/op22/shaders/" + p.name)
            check_apk.verify(apk)
            (source / next(iter(shaders.REQUIRED))).unlink()
            with self.assertRaises(ValueError):
                shaders.stage(source, out)

    def test_bad_spirv(self):
        self.assertFalse(shaders.valid_spirv(b"invalid"))
        self.assertFalse(shaders.valid_spirv(b"\x03\x02\x23\x07" + b"\x00"*17))

if __name__ == "__main__":
    unittest.main()
