"""Audit duplicate observations and freshness without inventing canonical identities."""
import sqlite3,json
from pathlib import Path
from datetime import date
def run(folder=Path("v18_global")):
    with sqlite3.connect(folder/"gfid.sqlite") as db:
        db.row_factory=sqlite3.Row
        db.executescript("""CREATE INDEX IF NOT EXISTS obs_match ON observations(competition,season,match_date,home_raw,away_raw);
CREATE INDEX IF NOT EXISTS obs_status ON observations(status,match_date);
CREATE VIEW IF NOT EXISTS duplicate_candidates AS SELECT source_commit,competition,season,match_date,home_raw,away_raw,count(*) AS n FROM observations GROUP BY source_commit,competition,season,match_date,home_raw,away_raw HAVING count(*)>1;
CREATE VIEW IF NOT EXISTS source_team_candidates AS SELECT DISTINCT competition,home_raw AS team FROM observations UNION SELECT DISTINCT competition,away_raw AS team FROM observations;""")
        dup=[dict(r) for r in db.execute("SELECT * FROM duplicate_candidates")]
        coverage=[dict(r) for r in db.execute("SELECT source_commit,competition,season,status,count(*) AS n,min(match_date) AS first_date,max(match_date) AS last_date FROM observations GROUP BY 1,2,3,4")]
        teams=db.execute("SELECT count(*) FROM source_team_candidates").fetchone()[0]
        latest=db.execute("SELECT max(match_date) FROM observations WHERE status='RESULT_REPORTED'").fetchone()[0]
        asof=date.fromisoformat(json.loads((folder/"manifest.json").read_text())["collected_at"][:10])
        age=(asof-date.fromisoformat(latest)).days if latest else None
    (folder/"quality_report.json").write_text(json.dumps({"duplicate_candidates":dup,"coverage":coverage,"source_team_candidates":teams,"latest_result":latest,"result_age_days":age,"freshness_status":"STALE" if age is None or age>2 else "RECENT_NOT_VERIFIED","formal_eligible":False},ensure_ascii=False,indent=2))
if __name__=="__main__":run()
