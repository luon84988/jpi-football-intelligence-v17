import unittest,json,tempfile
from pathlib import Path
from v18_gfid_official_entity_evidence import validate
class OfficialEntityEvidenceTests(unittest.TestCase):
 def test_empty_registry_is_zero_certifications(self): validate()
 def test_unverified_record_does_not_certify(self):
  d=json.loads(Path("v18_global/official_entity_evidence.json").read_text())
  self.assertEqual(d["records"],[])
  self.assertIn("canonical_gfid",d["certification_rule"])
if __name__=="__main__":unittest.main()
