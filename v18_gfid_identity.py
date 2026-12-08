"""Build conservative source-scoped fixture candidates; never claim global identity."""
import hashlib,json,sqlite3
from pathlib import Path
def fixture_key(competition,season,match_date,home,away):
    payload=["openfootball",competition,season,match_date,home,away]
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
def run(folder=Path("v18_global")):
    manifest=json.loads((folder/"manifest.json").read_text())
    commit=manifest["source_commit"]
    with sqlite3.connect(folder/"gfid.sqlite") as db:
        db.execute("CREATE TABLE IF NOT EXISTS fixture_candidates (candidate_id TEXT, source_commit TEXT, dataset TEXT, row_index INTEGER, PRIMARY KEY(source_commit,dataset,row_index), FOREIGN KEY(source_commit,dataset,row_index) REFERENCES observations(source_commit,dataset,row_index))")
        db.execute("PRAGMA foreign_keys=ON")
        rows=db.execute("SELECT dataset,row_index,competition,season,match_date,home_raw,away_raw FROM observations WHERE source_commit=? AND substr(competition,-2) IN ('.1','.2')",(commit,)).fetchall()
        db.execute("DELETE FROM fixture_candidates WHERE source_commit=?",(commit,))
        for dataset,i,competition,season,match_date,h,a in rows:
            key=fixture_key(competition,season,match_date,h,a)
            db.execute("INSERT OR IGNORE INTO fixture_candidates VALUES (?,?,?,?)",(key,commit,dataset,i))
        db.execute("CREATE TABLE IF NOT EXISTS team_candidates (team_id TEXT PRIMARY KEY, country_code TEXT, raw_name TEXT, UNIQUE(country_code,raw_name))")
        for _,_,competition,_,_,h,a in rows:
            country=competition.split(".")[0]
            for name in (h,a):
                tid=hashlib.sha256(json.dumps(["openfootball",country,name],ensure_ascii=False).encode()).hexdigest()
                db.execute("INSERT OR IGNORE INTO team_candidates VALUES (?,?,?)",(tid,country,name))
        current_teams=len({(competition.split(".")[0],name) for _,_,competition,_,_,h,a in rows for name in (h,a)})
        groups=db.execute("SELECT candidate_id,count(*) FROM fixture_candidates WHERE source_commit=? AND EXISTS (SELECT 1 FROM observations o WHERE o.source_commit=fixture_candidates.source_commit AND o.dataset=fixture_candidates.dataset AND o.row_index=fixture_candidates.row_index AND substr(o.competition,-2) IN ('.1','.2')) GROUP BY candidate_id",(commit,)).fetchall()
        if sum(n for _,n in groups)!=len(rows):raise ValueError("identity coverage mismatch")
        report={"source_commit":commit,"observations":len(rows),"current_team_candidates":current_teams,"unique_candidate_groups":len(groups),"ambiguous_groups":sum(n>1 for _,n in groups),"canonical_identity_verified":False,"formal_eligible":False}
        if db.execute("PRAGMA foreign_key_check").fetchone():raise ValueError("foreign key violation")
    (folder/"identity_report.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
if __name__=="__main__":run()
