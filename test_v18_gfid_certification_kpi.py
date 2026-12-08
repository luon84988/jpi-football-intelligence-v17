import json,tempfile,unittest
from pathlib import Path
from v18_gfid_certification_kpi import calculate
class CertificationKpiTests(unittest.TestCase):
 def test_candidates_never_count_as_certified(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);(p/"official_entity_evidence.json").write_text(json.dumps({"records":[]}))
   calculate(p);r=json.loads((p/"certification_kpi.json").read_text())
   self.assertEqual(r["formal_certified_teams"],0);self.assertEqual(r["formal_certified_matches"],0);self.assertEqual(r["evidence_completeness_pct"],0)
 def test_one_source_cannot_certify(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);row={"entity_type":"team","official_entity_id":"T1","review_status":"VERIFIED","source_id":"S1","source_record_id":"R1","official_name":"Team","source_url":"https://example.org/team","captured_at_utc":"2026-01-01T00:00:00Z","snapshot_sha256":"a"*64,"license_status":"LICENSED","reviewer_id":"A"}
   (p/"official_entity_evidence.json").write_text(json.dumps({"records":[row]}))
   calculate(p);r=json.loads((p/"certification_kpi.json").read_text());self.assertEqual(r["formal_certified_teams"],0)
if __name__=="__main__":unittest.main()
