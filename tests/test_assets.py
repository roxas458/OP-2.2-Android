import tempfile
import unittest
from pathlib import Path
from tools.inspect_assets import inspect
class AssetTests(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "FSGAME.LTX").write_text("")
            (root / "gamedata").mkdir()
            (root / "gamedata.db0").write_bytes(b"test")
            (root / "other.txt").write_text("")
            result = inspect(root)
            self.assertTrue(result["has_fsgame"])
            self.assertTrue(result["has_gamedata"])
            self.assertEqual(result["archive_candidates"], [{"name": "gamedata.db0", "bytes": 4}])
            self.assertFalse(result["compatibility_verified"])
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(inspect(d)["archive_candidates"], [])
if __name__ == "__main__":
    unittest.main()
