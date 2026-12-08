import unittest,json
from pathlib import Path
from v18_gfid_official_entity_evidence import validate
class OfficialEntityEvidenceTests(unittest.TestCase):
 def test_pending_boca_records_do_not_certify(self):
  validate()
  d=json.loads(Path("v18_global/official_entity_evidence.json").read_text())
  rows=[r for r in d["records"] if r["official_entity_id"]=="30-52541883-5"]
  self.assertGreaterEqual(len(rows),2)
  self.assertTrue(all(r["review_status"]=="PENDING_REVIEW" for r in rows))
  self.assertTrue(all(r["license_status"]=="PENDING" for r in rows))
  self.assertIn("canonical_gfid",d["certification_rule"])
if __name__=="__main__":unittest.main()
