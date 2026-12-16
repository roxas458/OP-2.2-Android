import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import patch_legacy_tables as tables
import patch_legacy_input as controls
import analyze_startup

class Legacy030Tests(unittest.TestCase):
    def test_localization_patch(self):
        source = b"\n".join((b"extern const xr_token* GetLanguagesToken();",
                           tables.OLD_INIT, tables.OLD_LOAD, tables.OLD_ENTRIES,
                           tables.OLD_PLACEHOLDER))
        patched = tables.adapt(source)
        self.assertEqual(tables.adapt(patched), patched)
        self.assertIn(b"FS.file_find_prefix", patched)
        self.assertIn(b"Configured table absent", patched)
        self.assertIn(b'STRING_ID("version")', patched)
        self.assertIn(b'No valid string table entries', patched)
        self.assertIn(b'op22_text::select(*entry', patched)
        self.assertIn(b'Required localization version entry loaded', patched)
        self.assertIn(b'missing_text <= 3', patched)
        self.assertIn(b'TinyXML text probe: ASCII=%u CP1251=%u UTF8=%u', patched)

    def test_localization_rejects_changed_upstream(self):
        with self.assertRaises(ValueError):
            tables.adapt(b"unexpected upstream revision")

    def test_input_patch(self):
        source = b"\n".join(old for old, _ in controls.PATCHES)
        patched = controls.adapt(source)
        self.assertEqual(controls.adapt(patched), patched)
        self.assertIn(b"%255s %255s", patched)
        self.assertIn(b"Unsupported legacy unbind action", patched)

    def test_input_rejects_changed_upstream(self):
        with self.assertRaises(ValueError):
            controls.adapt(b"unexpected upstream revision")

    def test_startup_report(self):
        text = """--Found base arch: [gamedata.dbz_patch]
FS: 82150 files cached, 0Kb memory used.
Shader loaded successfully: ui.vert.spv
[OP22] String table language: rus
[OP22] Localization probe $game_config$ text\\rus: 2 XML, 0 configured matches
[OP22] Configured table absent: articles.xml
[OP22] Loaded 45 localization entries
! cant find corresponding [id] for action_name [creep]
! Unknown command: bolt_visual
[error]Description   : missing original XML
[lua vm] init
DevRender::Create OK
"""
        result = analyze_startup.inspect(text)
        self.assertEqual(result["archive_count"], 1)
        self.assertEqual(result["indexed_files"], [82150])
        self.assertEqual(result["shader_loads"], 1)
        self.assertEqual(result["languages"], ["rus"])
        self.assertEqual(result["missing_tables"], ["articles.xml"])
        self.assertEqual(result["localization_entries"], [45])
        self.assertEqual(result["unsupported_actions"], ["creep"])
        self.assertEqual(result["unknown_commands"], ["bolt_visual"])
        self.assertTrue(result["lua_initialized"])
        self.assertFalse(result["main_menu_verified"])

if __name__ == "__main__":
    unittest.main()
