import unittest
from tools.check_mimalloc import REVISION, EXPECTED, has_upstream_fix

class MimallocTests(unittest.TestCase):
    def test_known(self):
        self.assertTrue(has_upstream_fix(REVISION, EXPECTED))
    def test_unrecognized_revision(self):
        self.assertFalse(has_upstream_fix("different", EXPECTED))
    def test_missing_fix(self):
        self.assertFalse(has_upstream_fix(REVISION, EXPECTED.replace("bsize - _mi_os_page_size()", "bsize")))
