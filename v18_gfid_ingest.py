"""Normalize pinned raw catalog into an auditable SQLite research snapshot."""
import json,sqlite3,hashlib
from datetime import date,datetime
from pathlib import Path
def run(folder=Path("v18_global")):
    manifest=json.loads((folder/"manifest.json").read_text())
    asof=datetime.fromisoformat(manifest["collected_at"]).date()
    with sqlite3.connect(folder/"gfid.sqlite") as db:
        db.executescript("""CREATE TABLE IF NOT EXISTS observations (source_commit TEXT, dataset TEXT, row_index INTEGER, competition TEXT, season TEXT, match_date TEXT, local_time TEXT, home_raw TEXT, away_raw TEXT, home_goals INTEGER, away_goals INTEGER, status TEXT, raw_hash TEXT, PRIMARY KEY(source_commit,dataset,row_index));""")
        counts={}
        for ds in manifest["datasets"]:
            raw=(folder/ds["path"].replace("/","__")).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=ds["sha256"]:raise ValueError("hash mismatch")
            season,filename=ds["path"].split("/")
            for i,m in enumerate(json.loads(raw)["matches"]):
                try:
                    day=date.fromisoformat(m["date"])
                    h,a=m["team1"],m["team2"]
                    if not isinstance(h,str) or not isinstance(a,str) or not h.strip() or not a.strip() or h==a:raise ValueError("team")
                except (ValueError,TypeError,KeyError):
                    counts["INVALID"]=counts.get("INVALID",0)+1;continue
                score=m.get("score");ft=score.get("ft") if isinstance(score,dict) else None
                valid=isinstance(ft,list) and len(ft)==2 and all(type(g)==int and g>=0 for g in ft)
                status="RESULT_REPORTED" if valid and day<=asof else "FUTURE_CANDIDATE" if day>asof and not valid else "UNRESOLVED"
                g1,g2=ft if status=="RESULT_REPORTED" else (None,None)
                db.execute("INSERT OR IGNORE INTO observations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",(manifest["source_commit"],ds["path"],i,filename.removesuffix(".json"),season,day.isoformat(),m.get("time"),h,a,g1,g2,status,ds["sha256"]))
                counts[status]=counts.get(status,0)+1
        total=db.execute("SELECT count(*) FROM observations WHERE source_commit=? AND substr(competition,-2) IN ('.1','.2')",(manifest["source_commit"],)).fetchone()[0]
        if total!=sum(v for k,v in counts.items() if k!="INVALID"):raise ValueError("count mismatch")
        if db.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise ValueError("database integrity")
    (folder/"database_report.json").write_text(json.dumps({"counts":counts,"rows":total,"source_commit":manifest["source_commit"],"formal_eligible":False,"identity_verified":False},indent=2))
if __name__=="__main__":run()
