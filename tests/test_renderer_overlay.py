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


class NgxHeaderTests(unittest.TestCase):
    def test_guard_and_preserve(self):
        from tools.patch_renderer import adapt_hw
        source = b'// copyright\n#include "nvsdk_ngx_vk.h"  // original comment\n#include "vk_sl.h"\n'
        expected = b'// copyright\n#if !defined(__aarch64__)\n#include "nvsdk_ngx_vk.h"  // original comment\n#endif\n#include "vk_sl.h"\n'
        self.assertEqual(adapt_hw(source), expected)
        self.assertEqual(adapt_hw(expected), expected)

    def test_reject_missing_include(self):
        from tools.patch_renderer import adapt_hw
        with self.assertRaises(ValueError):
            adapt_hw(b"unknown")
