"""Fail-closed validator for GFID dual-human review and source rights decisions."""
import json
from pathlib import Path
APPROVED={"APPROVED","APPROVED_LIMITED_SCOPE"}
def validate(root=Path("v18_global")):
 review=json.loads((root/"reviews/boca_dual_review_signoff.json").read_text())
 rights=json.loads((root/"rights_review/boca_source_rights_matrix_v1.json").read_text())
 attest=review.get("reviewer_attestations",[])
 ids=[x.get("reviewer_id") for x in attest if x.get("reviewer_id")]
 signatures=[x.get("signature_reference") for x in attest if x.get("signature_reference")]
 signed=[x for x in attest if x.get("signed_at_utc") and x.get("decision")=="APPROVE"]
 two_humans=(len(ids)==2 and len(set(ids))==2 and len(signatures)==2 and len(set(signatures))==2 and len(signed)==2)
 rights_ok=(len(rights.get("sources",[]))>=2 and all(x.get("decision") in APPROVED and x.get("reviewer_id") and x.get("reviewed_at_utc") and x.get("legal_basis_url") for x in rights["sources"]))
 eligible=two_humans and rights_ok and review.get("conflict_declaration") is not None
 result={"dual_review_complete":two_humans,"source_rights_complete":rights_ok,"formal_certification_eligible":eligible,"reviewer_count":len(ids),"rights_sources":len(rights.get("sources",[]))}
 print(json.dumps(result,ensure_ascii=False))
 return result
if __name__=="__main__":
 import argparse
 parser=argparse.ArgumentParser()
 parser.add_argument("--enforce",action="store_true",help="exit non-zero when formal certification is not eligible")
 args=parser.parse_args()
 r=validate()
 (Path("v18_global/reviews")/"boca_dual_review_gate_report.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n")
 if args.enforce and not r["formal_certification_eligible"]:
  raise SystemExit("GFID certification blocked: missing independent human signoffs or approved rights evidence")
