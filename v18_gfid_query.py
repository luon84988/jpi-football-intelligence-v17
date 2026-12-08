"""Read-only research data service. Never expose observations as certified fixtures."""
import argparse,json,sqlite3
from pathlib import Path
def query(path,competition,team=None,limit=20):
    if not 1<=limit<=200:raise ValueError("limit")
    if not competition.endswith((".1",".2")):raise ValueError("competition outside scope")
    manifest=json.loads((path.parent/"manifest.json").read_text())
    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
        db.row_factory=sqlite3.Row
        sql="SELECT dataset,row_index,competition,season,match_date,local_time,home_raw,away_raw,home_goals,away_goals,status,raw_hash FROM observations WHERE source_commit=? AND competition=? AND match_date >= '2020-01-01'"
        args=[manifest["source_commit"],competition]
        if team:sql+=" AND (home_raw=? OR away_raw=?)";args.extend([team,team])
        sql+=" ORDER BY match_date DESC,dataset,row_index LIMIT ?";args.append(limit)
        rows=[dict(r) for r in db.execute(sql,args)]
    return {"source_commit":manifest["source_commit"],"collected_at":manifest["collected_at"],"competition":competition,"records":rows,"identity_verified":False,"formal_eligible":False,"status_semantics":"stored observation status; not live certified"}
def main():
    p=argparse.ArgumentParser();p.add_argument("database",type=Path);p.add_argument("competition");p.add_argument("--team");p.add_argument("--limit",type=int,default=20);p.add_argument("--output",type=Path);a=p.parse_args()
    r=query(a.database,a.competition,a.team,a.limit)
    data=json.dumps(r,ensure_ascii=False,indent=2)
    if a.output:a.output.write_text(data)
    print(data)
if __name__=="__main__":main()
