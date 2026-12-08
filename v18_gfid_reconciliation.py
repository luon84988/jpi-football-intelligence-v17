"""Produce actionable reconciliation queues without guessing fixture identities or scores."""
import json,sqlite3
from pathlib import Path
from collections import defaultdict,Counter
from datetime import datetime
def run(folder=Path("v18_global")):
    manifest=json.loads((folder/"manifest.json").read_text());commit=manifest["source_commit"];cutoff=datetime.fromisoformat(manifest["collected_at"]).date().isoformat()
    with sqlite3.connect(folder/"gfid.sqlite") as db:
        db.row_factory=sqlite3.Row
        rows=[dict(r) for r in db.execute("""SELECT o.*,f.candidate_id FROM observations o LEFT JOIN fixture_candidates f ON o.source_commit=f.source_commit AND o.dataset=f.dataset AND o.row_index=f.row_index WHERE o.source_commit=? AND substr(o.competition,-2) IN ('.1','.2') AND o.match_date>='2020-01-01'""",(commit,))]
    groups=defaultdict(list)
    for r in rows:
        if r["candidate_id"]:groups[r["candidate_id"]].append(r)
    conflicts=[]; counts=Counter()
    for fid,rs in groups.items():
        if len(rs)<2:continue
        dates={r["match_date"] for r in rs}; scores={(r["home_goals"],r["away_goals"]) for r in rs if r["status"]=="RESULT_REPORTED"}
        reason="CONFLICTING_REPORTED_SCORES" if len(scores)>1 else "MULTIPLE_DATES" if len(dates)>1 else "REPEATED_OBSERVATION"
        counts[reason]+=1;conflicts.append({"candidate_id":fid,"reason":reason,"observations":rs,"resolution":"PENDING_INDEPENDENT_EVIDENCE"})
    unresolved=[]
    for r in rows:
        if r["status"]=="UNRESOLVED" or (r["status"]=="FUTURE_CANDIDATE" and r["match_date"]<cutoff):
            unresolved.append({"observation":r,"reason":"STALE_FUTURE_STATUS" if r["status"]=="FUTURE_CANDIDATE" else "UNRESOLVED_RESULT_OR_STATUS","resolution":"PENDING_INDEPENDENT_EVIDENCE"})
    report={"source_commit":commit,"cutoff":cutoff,"ambiguous_groups":len(conflicts),"conflict_categories":dict(counts),"result_review_rows":len(unresolved),"result_review_categories":dict(Counter(r["reason"] for r in unresolved)),"resolved":0,"formal_eligible":False}
    (folder/"reconciliation_queue.json").write_text(json.dumps({"report":report,"identity_review":conflicts,"result_review":unresolved},ensure_ascii=False))
    print(json.dumps(report))
if __name__=="__main__":run()
