"""Inspect actual SQLite data without promoting research observations to certified evidence."""
import sqlite3,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
def inspect(path):
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro",uri=True) as db:
        integrity=db.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity!="ok":raise ValueError("integrity failure")
        cols={r[1] for r in db.execute("PRAGMA table_info(observations)")}
        required={"match_date","status","competition","source_commit"}
        if not required<=cols:raise ValueError("unexpected schema")
        where="match_date >= '2020-01-01' AND substr(competition,-2) IN ('.1','.2')"
        rows=db.execute("SELECT source_commit,status,count(*) FROM observations WHERE "+where+" GROUP BY source_commit,status").fetchall()
        excluded=db.execute("SELECT count(*) FROM observations WHERE NOT ("+where+") OR match_date IS NULL OR competition IS NULL").fetchone()[0]
        return {"sha256":digest,"integrity":integrity,"observations_by_revision":[{"source_commit":r[0],"status":r[1],"count":r[2]} for r in rows],"excluded_scope_rows":excluded,"canonical_count":None,"audit_verified":False,"formal_eligible":False}
def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument("database",type=Path);p.add_argument("--output",type=Path,default=Path("gfid_observation_audit.json"));a=p.parse_args()
    result={"observed_at":datetime.now(timezone.utc).isoformat(),"database":inspect(a.database)}
    a.output.write_text(json.dumps(result,indent=2));print(json.dumps(result))
if __name__=="__main__":main()
