import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import analyze_startup

class LocalizationLogTests(unittest.TestCase):
    def test_previous_rejections(self):
        result = analyze_startup.inspect(
            "[OP22] Invalid localization entry in a.xml at index 0\n"
            "[OP22] Invalid localization entry in a.xml at index 1\n"
            "[OP22] Invalid localization entry in b.xml at index 0\n")
        self.assertEqual(result["legacy_rejected_text_count"], 3)
        self.assertEqual(result["legacy_rejected_tables"], {"a.xml": 2, "b.xml": 1})
        self.assertFalse(result["localization_version_loaded"])

    def test_new_table_summary_and_probes(self):
        result = analyze_startup.inspect(
            "[OP22] TinyXML text probe: ASCII=1 CP1251=0 UTF8=1\n"
            "[OP22] TinyXML language probe: nested=1 tagged=0\n"
            "[OP22] Localization table a.xml: accepted=42 missing_id=2 missing_text=3 duplicates=1\n"
            "[OP22] Required localization version entry loaded\n")
        self.assertEqual(result["localization_table_stats"], [
            {"table": "a.xml", "accepted": 42, "missing_id": 2, "missing_text": 3, "duplicates": 1}])
        self.assertEqual(result["tinyxml_text_probes"], [{"ascii": True, "cp1251": False, "utf8": True}])
        self.assertEqual(result["tinyxml_language_probes"], [{"nested": True, "tagged": False}])
        self.assertTrue(result["localization_version_loaded"])

if __name__ == "__main__":
    unittest.main()
