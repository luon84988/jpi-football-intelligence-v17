import unittest
from v18_gfid_acceptance import evaluate
class AcceptanceTests(unittest.TestCase):
    def test_missing(self):
        r=evaluate({});self.assertEqual(r["final_gate"],0);self.assertEqual(r["passed_metrics"],0)
    def test_zero_denominator(self):
        e={"audit_verified":True,"evidence_refs":["audit"],"definition":"coverage","observed_at":"2026-12-08","numerator":0,"denominator":0}
        self.assertEqual(evaluate({"DE-A01":e})["metrics"]["DE-A01"]["status"],"BLOCKED")
    def test_unverified(self):
        self.assertEqual(evaluate({"DE-A01":{"numerator":1,"denominator":1}})["metrics"]["DE-A01"]["status"],"BLOCKED")
if __name__=="__main__":unittest.main()
