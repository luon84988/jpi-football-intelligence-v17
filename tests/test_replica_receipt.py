import unittest
from scripts.upload_observations import ExportError, verify_replica


class TestReceipt(unittest.TestCase):
    def test_receipt(self):
        r = dict(status="verified", count=3, computed=0, formal=False, at="time", hash="a"*64)
        source = dict(observed_at="time", snapshot_hash="a"*64, matches=3, replica=r)
        verify_replica(source)
        for patch in [dict(formal=True), dict(hash="b"*64), dict(computed=4), dict(at="old"),
                      dict(status="failed"), dict(count=1)]:
            with self.assertRaises(ExportError):
                verify_replica(dict(source, replica={**r, **patch}))
