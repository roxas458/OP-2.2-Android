import struct
import tempfile
import unittest
from pathlib import Path
from tools.archive_probe import probe, inventory
from tools.check_runtime import missing_dependencies

class RuntimeArchiveTests(unittest.TestCase):
    def test_squashfs_hint(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"data.sq0"
            p.write_bytes(b"hsqs"+b"\x00"*16)
            self.assertEqual(probe(p)["format_hint"],"squashfs-magic")
            self.assertFalse(probe(p)["verified"])
            self.assertEqual(len(inventory(d)),1)
    def test_chunk_bounds(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"data.db0"
            p.write_bytes(struct.pack("<II",1,100))
            self.assertEqual(probe(p)["format_hint"],"unknown")
            p.write_bytes(struct.pack("<II",1,2)+b"ab")
            self.assertEqual(probe(p)["format_hint"],"possible-chunk-header")
    def test_deps(self):
        s = "Shared library: [libc.so]\nShared library: [libSDL2.so]\nShared library: [libextra.so]"
        self.assertEqual(missing_dependencies(s,{"libSDL2.so"}),{"libextra.so"})
