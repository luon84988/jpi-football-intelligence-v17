"""Boca review preflight. Local JSON is not authenticated human testimony."""
import json
from pathlib import Path
APPROVED={"APPROVED","APPROVED_LIMITED_SCOPE"}
EXPECTED={"BOCA_OFFICIAL_STATUTE","AFA_OFFICIAL_AFFILIATED_CLUBS","ARGENTINA_OFFICIAL_GAZETTE"}

def evaluate(review, rights):
    sources=rights.get("sources",[])
    ids=[x.get("source_id") for x in sources]
    rights_shape=(len(ids)==len(EXPECTED) and set(ids)==EXPECTED and all(
        x.get("decision") in APPROVED and x.get("reviewer_id") and
        x.get("reviewed_at_utc") and x.get("legal_basis_url") for x in sources))
    # No trusted external signature verifier is installed. Never accept
    # self-authored JSON, URLs or a claimed verification flag as proof.
    return {"dual_review_complete":False,"source_rights_complete":False,
            "formal_certification_eligible":False,
            "reviewer_count":sum(bool(x.get("reviewer_id")) for x in review.get("reviewer_attestations",[])),
            "rights_sources":len(ids),"rights_metadata_complete":bool(rights_shape),
            "blockers":["AUTHENTICATED_HUMAN_SIGNATURE_VERIFIER_NOT_IMPLEMENTED",
                        "INDEPENDENT_RIGHTS_APPROVAL_VERIFIER_NOT_IMPLEMENTED"]}

def validate(root=Path("v18_global")):
    review=json.loads((root/"reviews/boca_dual_review_signoff.json").read_text())
    rights=json.loads((root/"rights_review/boca_source_rights_matrix_v1.json").read_text())
    result=evaluate(review,rights)
    print(json.dumps(result,ensure_ascii=False))
    return result

def self_test():
    import unittest
    class GateTests(unittest.TestCase):
        def test_forged_approvals(self):
            review={"reviewer_attestations":[{"reviewer_id":i,"decision":"APPROVE","signature_reference":i,"signed_at_utc":"2026-12-10T00:00:00Z"} for i in ("a","b")],"conflict_declaration":{}}
            rights={"sources":[{"source_id":i,"decision":"APPROVED","reviewer_id":"a","reviewed_at_utc":"2026-12-10T00:00:00Z","legal_basis_url":"https://example.invalid"} for i in EXPECTED]}
            result=evaluate(review,rights)
            self.assertTrue(result["rights_metadata_complete"])
            self.assertFalse(result["formal_certification_eligible"])
            self.assertFalse(result["dual_review_complete"])
            self.assertFalse(result["source_rights_complete"])
            rights["sources"].pop()
            self.assertFalse(evaluate(review,rights)["rights_metadata_complete"])
            rights["sources"].append(rights["sources"][0])
            self.assertFalse(evaluate(review,rights)["rights_metadata_complete"])
        def test_empty(self):
            self.assertFalse(evaluate({}, {})["formal_certification_eligible"])
    result=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(GateTests))
    if not result.wasSuccessful():
        raise SystemExit(1)

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--enforce",action="store_true")
    args=parser.parse_args()
    self_test()
    r=validate()
    (Path("v18_global/reviews")/"boca_dual_review_gate_report.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n")
    if args.enforce and not r["formal_certification_eligible"]:
        raise SystemExit("GFID certification blocked: trusted verification unavailable")
