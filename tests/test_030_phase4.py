import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import patch_game_lifecycle as life
import preflight_overlays as preflight
import patch_legacy_resources as res

class Phase4Tests(unittest.TestCase):
    def test_lifecycle_overlays(self):
        for path, patches in life.PATCHES.items():
            original = b"\n".join(old for old, _ in patches)
            with self.subTest(path=path):
                changed = life.adapt(original, patches)
                self.assertNotEqual(original, changed)
                self.assertEqual(life.adapt(changed, patches), changed)
                with self.assertRaises(ValueError):
                    life.adapt(b"changed upstream", patches)

    def test_build_plan_order(self):
        preflight.check_order((ROOT / "tools/build_engine.sh").read_text(), preflight.plan())
        with self.assertRaises(ValueError):
            preflight.check_order("", preflight.plan())

    def test_sequential_preflight(self):
        module = SimpleNamespace(__name__="fixture", REVISION=life.REVISION)
        def first(data):
            return data.replace(b"alpha", b"beta")
        def second(data):
            return data.replace(b"beta", b"gamma")
        steps = [(module, [("fixture.cpp", first), ("fixture.cpp", second)])]
        result = preflight.simulate(lambda _: b"alpha", steps)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["after_sha256"], result[1]["before_sha256"])
        with self.assertRaisesRegex(ValueError, "made no change"):
            preflight.simulate(lambda _: b"missing", steps)

    def test_vulkan_format_checks(self):
        source = b"\n".join(old for old, _ in res.DDS_PATCHES)
        result = res.adapt(source, res.DDS_PATCHES)
        self.assertEqual(result.count(b"vkGetPhysicalDeviceImageFormatProperties"), 2)
        self.assertIn(b"VK_IMAGE_CREATE_CUBE_COMPATIBLE_BIT", result)
        self.assertEqual(res.adapt(result, res.DDS_PATCHES), result)

if __name__ == "__main__":
    unittest.main()
