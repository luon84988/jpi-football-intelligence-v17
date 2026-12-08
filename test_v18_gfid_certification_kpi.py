import json,tempfile,unittest
from pathlib import Path
from v18_gfid_certification_kpi import calculate
class CertificationKpiTests(unittest.TestCase):
 def test_empty_registry_is_zero(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);(p/"official_entity_evidence.json").write_text(json.dumps({"records":[]}))
   calculate(p);r=json.loads((p/"certification_kpi.json").read_text())
   self.assertEqual(r["formal_certified_teams"],0);self.assertEqual(r["formal_certified_matches"],0);self.assertEqual(r["evidence_completeness_pct"],0)
 def test_pending_evidence_completeness_not_misreported_as_zero(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);row={"entity_type":"club","official_entity_id":"T1","review_status":"PENDING_REVIEW","source_id":"S1","source_record_id":"R1","official_name":"Team","jurisdiction":"AR","source_url":"https://example.org/team","captured_at_utc":"2026-01-01T00:00:00Z","snapshot_sha256":"a"*64,"raw_response_sha256":None,"license_status":"PENDING","reviewer_id":None,"independent_reviewer_id":None}
   (p/"official_entity_evidence.json").write_text(json.dumps({"records":[row]}))
   calculate(p);r=json.loads((p/"certification_kpi.json").read_text())
   self.assertEqual(r["formal_certified_teams"],0);self.assertGreater(r["evidence_completeness_pct"],0);self.assertLess(r["evidence_completeness_pct"],100);self.assertEqual(r["evidence_required_slots"],12)
if __name__=="__main__":unittest.main()
