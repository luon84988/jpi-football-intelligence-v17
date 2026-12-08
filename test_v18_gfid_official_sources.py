import unittest,json,tempfile
from pathlib import Path
from v18_gfid_official_sources import validate
class OfficialSourceTests(unittest.TestCase):
 def test_checked_in_registry(self): validate()
 def test_registry_marks_no_unapproved_access(self):
  d=json.loads(Path("v18_global/official_reference_sources.json").read_text())
  self.assertTrue(d["policy"]["no_unauthorized_scraping"])
  self.assertTrue(all(s["reuse_status"]!="APPROVED" for s in d["sources"]))
if __name__=="__main__":unittest.main()
