import unittest
from tools.patch_renderer import adapt, OLD, NEW

class RendererOverlayTests(unittest.TestCase):
    def test_patch_preserves_unrelated_bytes(self):
        before = b"// Copyright notice\n" + OLD + b"\nreturn cfg;\n"
        self.assertEqual(adapt(before), b"// Copyright notice\n" + NEW + b"\nreturn cfg;\n")

    def test_idempotent(self):
        self.assertEqual(adapt(adapt(OLD)), NEW)

    def test_reject_unknown_source(self):
        for source in (b"unknown", OLD + OLD):
            with self.assertRaises(ValueError):
                adapt(source)
