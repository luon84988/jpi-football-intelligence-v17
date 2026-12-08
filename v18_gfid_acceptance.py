"""Fail-closed GFID acceptance evaluator. Evidence must be independently audited before use."""
import json,math
from pathlib import Path
from datetime import datetime,timezone
TARGETS=[100,95,99,99,100,99.9,100,0,0,100,100,100,95,99,0,100,30,100]
GROUPS=[[1,2,11],[3,6,10,12],[7,8,9],[4,5,14],[13],[16,17],[15,18]]
def evaluate(evidence):
    metrics={}
    for i,target in enumerate(TARGETS,1):
        key=f"DE-A{i:02d}"; e=evidence.get(key,{})
        result={"target":target,"status":"BLOCKED","reason":"No independently audited evidence"}
        if isinstance(e,dict) and e.get("audit_verified") is True and e.get("evidence_refs") and e.get("definition") and e.get("observed_at"):
            n,d=e.get("numerator"),e.get("denominator")
            if type(n) in (int,float) and math.isfinite(n) and n>=0:
                value=None
                if i in (15,17):value=n
                elif type(d) in (int,float) and math.isfinite(d) and 0<d and n<=d:value=100*n/d
                if value is not None:
                    passed=value<=target if i in (8,9,15) else value>=target
                    result.update(value=value,status="PASS" if passed else "FAIL",reason="Audited evidence supplied",evidence_refs=e["evidence_refs"])
        metrics[key]=result
    milestones={f"M{i}":("PASS" if all(metrics[f"DE-A{j:02d}"]["status"]=="PASS" for j in group) else "BLOCKED") for i,group in enumerate(GROUPS,1)}
    return {"generated_at":datetime.now(timezone.utc).isoformat(),"metrics":metrics,"milestones":milestones,"passed_metrics":sum(x["status"]=="PASS" for x in metrics.values()),"final_gate":int(all(x=="PASS" for x in milestones.values()))}
def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--evidence",default="gfid_audited_evidence.json");p.add_argument("--output",default="gfid_acceptance_report.json");p.add_argument("--enforce",action="store_true");a=p.parse_args()
    path=Path(a.evidence);e=json.loads(path.read_text()) if path.exists() else {}
    report=evaluate(e);Path(a.output).write_text(json.dumps(report,indent=2));print(json.dumps(report))
    if a.enforce and not report["final_gate"]:raise SystemExit(1)
if __name__=="__main__":main()
