"""Normalize OpenLigaDB observations in a separate ODbL research database."""
import json,sqlite3,hashlib
from datetime import datetime,timezone
from pathlib import Path
def ingest(folder,league):
    raw=(folder/("openligadb_"+league+".json")).read_bytes()
    report=json.loads((folder/"report.json").read_text())
    source=next(r for r in report["sources"] if r["source"]=="OpenLigaDB" and r.get("league")==league)
    digest=hashlib.sha256(raw).hexdigest()
    if digest!=source["sha256"]:raise ValueError("hash mismatch")
    rows=json.loads(raw); seen=set();counts={}
    with sqlite3.connect(folder/("openligadb_"+league+".sqlite")) as db:
        db.execute("CREATE TABLE IF NOT EXISTS fixtures (match_id INTEGER PRIMARY KEY, league_id INTEGER, kickoff_utc TEXT, home_id INTEGER, away_id INTEGER, home_name TEXT, away_name TEXT, status TEXT, observed_at TEXT, raw_hash TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS score_observations (match_id INTEGER, raw_hash TEXT, observed_at TEXT, home_goals INTEGER, away_goals INTEGER, result_type INTEGER, PRIMARY KEY(match_id,raw_hash))")
        for m in rows:
            mid=m["matchID"];h=m["team1"];a=m["team2"]
            if type(mid)!=int or mid in seen or h["teamId"]==a["teamId"]:raise ValueError("identity conflict")
            seen.add(mid)
            dt=datetime.fromisoformat(m["matchDateTimeUTC"].replace("Z","+00:00"))
            if dt.tzinfo is None:dt=dt.replace(tzinfo=timezone.utc)
            dt=dt.astimezone(timezone.utc)
            observed=datetime.fromisoformat(report["collected_at"])
            status="FINISHED_SCORE_PENDING" if m["matchIsFinished"] is True and dt<=observed else "FUTURE_CANDIDATE" if m["matchIsFinished"] is False and dt>observed else "UNRESOLVED"
            if status=="FINISHED_SCORE_PENDING":
                finals=[x for x in m.get("matchResults",[]) if x.get("resultTypeID")==2]
                if len(finals)==1:
                    f=finals[0];g1,g2=f.get("pointsTeam1"),f.get("pointsTeam2")
                    if all(type(g)==int and g>=0 for g in (g1,g2)):
                        db.execute("INSERT OR IGNORE INTO score_observations VALUES (?,?,?,?,?,?)",(mid,digest,report["collected_at"],g1,g2,2))
                        status="LEAGUE_FINAL_REPORTED"
            db.execute("INSERT OR REPLACE INTO fixtures VALUES (?,?,?,?,?,?,?,?,?,?)",(mid,m["leagueId"],dt.isoformat(),h["teamId"],a["teamId"],h["teamName"],a["teamName"],status,report["collected_at"],digest))
            counts[status]=counts.get(status,0)+1
        if db.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise ValueError("integrity")
    result={"league":league,"counts":counts,"source":"OpenLigaDB","license":"ODbL-1.0","attribution":"Data from OpenLigaDB (www.openligadb.de), licensed under ODbL 1.0","formal_eligible":False}
    (folder/("openligadb_"+league+"_normalized_report.json")).write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
def run(folder=Path("v18_source_expansion")):
    for league in ("bl1","bl2"):
        ingest(folder,league)
if __name__=="__main__":run()
