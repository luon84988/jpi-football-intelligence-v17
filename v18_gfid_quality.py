"""Audit duplicate observations and freshness without inventing canonical identities."""
import sqlite3,json
from pathlib import Path
from datetime import date
def run(folder=Path("v18_global")):
    manifest=json.loads((folder/"manifest.json").read_text())
    commit=manifest["source_commit"]
    with sqlite3.connect(folder/"gfid.sqlite") as db:
        db.row_factory=sqlite3.Row
        db.executescript("""CREATE INDEX IF NOT EXISTS obs_match ON observations(competition,season,match_date,home_raw,away_raw);
CREATE INDEX IF NOT EXISTS obs_status ON observations(status,match_date);
CREATE VIEW IF NOT EXISTS duplicate_candidates AS SELECT source_commit,competition,season,match_date,home_raw,away_raw,count(*) AS n FROM observations GROUP BY source_commit,competition,season,match_date,home_raw,away_raw HAVING count(*)>1;
CREATE VIEW IF NOT EXISTS source_team_candidates AS SELECT DISTINCT competition,home_raw AS team FROM observations UNION SELECT DISTINCT competition,away_raw AS team FROM observations;""")
        dup=[dict(r) for r in db.execute("SELECT * FROM duplicate_candidates WHERE source_commit=? AND substr(competition,-2) IN ('.1','.2')",(commit,))]
        coverage=[dict(r) for r in db.execute("SELECT source_commit,competition,season,status,count(*) AS n,min(match_date) AS first_date,max(match_date) AS last_date FROM observations WHERE source_commit=? AND substr(competition,-2) IN ('.1','.2') GROUP BY 1,2,3,4",(commit,))]
        teams=db.execute("SELECT count(*) FROM (SELECT competition,home_raw AS team FROM observations WHERE source_commit=? AND substr(competition,-2) IN ('.1','.2') UNION SELECT competition,away_raw FROM observations WHERE source_commit=? AND substr(competition,-2) IN ('.1','.2'))",(commit,commit)).fetchone()[0]
        latest=db.execute("SELECT max(match_date) FROM observations WHERE status='RESULT_REPORTED' AND source_commit=?",(commit,)).fetchone()[0]
        archive_rows=db.execute("SELECT count(*) FROM observations").fetchone()[0]
        current_rows=db.execute("SELECT count(*) FROM observations WHERE source_commit=? AND substr(competition,-2) IN ('.1','.2')",(commit,)).fetchone()[0]
        asof=date.fromisoformat(json.loads((folder/"manifest.json").read_text())["collected_at"][:10])
        age=(asof-date.fromisoformat(latest)).days if latest else None
    (folder/"quality_report.json").write_text(json.dumps({"source_commit":commit,"archive_observations":archive_rows,"current_observations":current_rows,"duplicate_candidates":dup,"coverage":coverage,"source_team_candidates":teams,"latest_result":latest,"result_age_days":age,"freshness_status":"STALE" if age is None or age>2 else "RECENT_NOT_VERIFIED","formal_eligible":False},ensure_ascii=False,indent=2))
if __name__=="__main__":run()
