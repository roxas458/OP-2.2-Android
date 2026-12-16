import unittest
from tools.prepare_profile import adapt
class ProfileTests(unittest.TestCase):
    def test_preserve_other_lines(self):
        original = b"$app_data_root$ = true| false| C:\\Users\\Data\r\n$game_data$ = true| true| $fs_root$| gamedata\\\r\n"
        result = adapt(original)
        self.assertIn(b"$app_data_root$ = true| false| $fs_root$| _appdata_\r\n", result)
        self.assertEqual(original.splitlines()[1], result.splitlines()[1])
    def test_missing(self):
        with self.assertRaises(ValueError):
            adapt(b"$game_data$ = true| true| $fs_root$| gamedata")
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            adapt(b"$app_data_root$ = x\n$app_data_root$ = y\n")
    def test_binary(self):
        with self.assertRaises(ValueError):
            adapt(b"\x00test")
