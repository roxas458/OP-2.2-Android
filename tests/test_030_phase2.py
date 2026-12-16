import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import patch_legacy_xml as xml
import patch_legacy_lua as lua
import patch_legacy_menu as menu
import patch_rml_vfs as vfs

class Phase2Tests(unittest.TestCase):
    def test_xml_overlay(self):
        source = b'#include "xrXMLParser.h"\n' + xml.ANCHOR
        result = xml.adapt(source)
        self.assertIn(b"XML include cycle/depth limit", result)
        self.assertIn(b"FS.file_find_prefix", result)
        self.assertEqual(xml.adapt(result), result)

    def test_lua_overlay(self):
        source = b"\n".join((lua.OLD_START, lua.OLD_COLLECT, lua.OLD_LOAD, lua.OLD_REG))
        result = lua.adapt(source)
        self.assertIn(b"Required Lua bootstrap", result)
        self.assertIn(b"Duplicate script namespace", result)
        self.assertEqual(lua.adapt(result), result)

    def test_menu_overlay(self):
        source = b'#include "ui_rml.h"\n' + menu.OLD
        result = menu.adapt(source)
        self.assertIn(b"LoadDocumentFromMemory", result)
        self.assertTrue(result.index(b'BuildDocument("main_menu.rml")') < result.index(b"LoadDocumentFromMemory"))
        self.assertEqual(menu.adapt(result), result)

    def test_rml_vfs_overlay(self):
        source = b'#include "ui_rml.h"\n' + vfs.OLD_INIT + b"\n" + vfs.ANCHOR
        result = vfs.adapt(source)
        self.assertIn(b"Rml::SetFileInterface", result)
        self.assertIn(b'ext != ".rml" && ext != ".rcss"', result)
        self.assertIn(b"reader->length() - base", result)
        self.assertEqual(vfs.adapt(result), result)

    def test_menu_structure_and_actions(self):
        markup = (ROOT / "native/compat/legacy_menu.rml").read_bytes()
        doc = ET.fromstring(markup)
        ids = [node.get("id") for node in doc.iter() if node.get("id")]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue({"stage", "scr-main", "set-main", "set-main-last-save",
                         "set-single", "set-single-dead", "set-newgame",
                         "msgbox", "mb-yes", "mb-no", "mb-ok"} <= set(ids))
        actions = {node.get("data-act") for node in doc.iter() if node.get("data-act")}
        self.assertEqual(actions, {"newgame", "continue", "return", "quit", "back",
                         "difficulty:gd_novice", "difficulty:gd_stalker",
                         "difficulty:gd_veteran", "difficulty:gd_master",
                         "mb-yes", "mb-no", "mb-ok"})
        self.assertIn(markup, menu.make_header(markup))
        self.assertIn("не оригинальный интерфейс", markup.decode("utf-8"))

    def test_changed_upstream_rejected(self):
        for adapt in (xml.adapt, lua.adapt, menu.adapt, vfs.adapt):
            with self.assertRaises(ValueError):
                adapt(b"unexpected upstream")

if __name__ == "__main__":
    unittest.main()
