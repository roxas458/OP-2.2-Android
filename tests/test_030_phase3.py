import hashlib
import io
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import patch_legacy_resources as res
import patch_mobile_runtime as runtime
import patch_inventory_ui as inv
import stage_touch_ui as touch
import audit_legacy_lua as audit

class Phase3Tests(unittest.TestCase):
    def test_asset_overlays(self):
        for patches in (res.DDS_PATCHES, res.MODEL_PATCHES):
            original = b"\n".join(old for old, _ in patches)
            patched = res.adapt(original, patches)
            self.assertEqual(res.adapt(patched, patches), patched)
            with self.assertRaises(ValueError):
                res.adapt(b"unexpected upstream", patches)

    def test_runtime_overlays(self):
        for patches in runtime.PATCHES.values():
            original = b"\n".join(old for old, _ in patches)
            patched = runtime.adapt(original, patches)
            self.assertEqual(runtime.adapt(patched, patches), patched)

    def test_inventory_layout(self):
        markup = (ROOT / "native/compat/legacy_inventory.rml").read_bytes()
        doc = ET.fromstring(markup)
        ids = [node.get("id") for node in doc.iter() if node.get("id")]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue({"stage", "ctx", "dd-pistol", "dd-automatic", "dd-knife",
                         "dd-binocular", "dd-detector", "dd-torch", "dd-helmet",
                         "dd-nv", "dd-biodet", "dd-outfit", "dd-bag", "dd-belt"} <= set(ids))
        self.assertIn(markup, inv.make_header(markup))
        src = b'#include "ui_rml.h"\n' + inv.OLD
        self.assertEqual(inv.adapt(inv.adapt(src)), inv.adapt(src))

    def test_touch_hashes(self):
        payloads = {name: name.encode() for name in touch.FILES}
        def archive(bad=False):
            blob = io.BytesIO()
            prefix = "assets/op22/touch/"
            with zipfile.ZipFile(blob, "w") as z:
                z.writestr(prefix+"manifest.json", json.dumps({
                    "revision": touch.REVISION,
                    "sha256": {k: hashlib.sha256(v).hexdigest() for k,v in payloads.items()}
                }))
                for k,v in payloads.items():
                    z.writestr(prefix+k, b"wrong" if bad and k == touch.FILES[0] else v)
            blob.seek(0)
            return zipfile.ZipFile(blob)
        with archive() as z:
            touch.verify(z)
        with archive(True) as z, self.assertRaises(ValueError):
            touch.verify(z)

    def test_offline_lua_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scripts = root/"game"/"gamedata"/"scripts"
            engine = root/"engine"/"ogsr_engine"/"xrGame"
            scripts.mkdir(parents=True)
            engine.mkdir(parents=True)
            (engine/"binding.cpp").write_text('def("get_weather", &get_weather);')
            (scripts/"example.script").write_text(
                'level.get_weather()\n-- level.fake_comment()\n'
                'local s = "level.fake_string()"\nlevel.missing_name()\n')
            result = audit.inspect(root/"game", root/"engine")
            self.assertEqual(result["script_count"], 1)
            self.assertEqual({x["call"]: x["name_seen_in_cpp"] for x in result["calls"]},
                             {"level.get_weather": True, "level.missing_name": False})

if __name__ == "__main__":
    unittest.main()
