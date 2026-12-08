"""Normalize OpenLigaDB observations in a separate ODbL research database."""
import json,sqlite3,hashlib
from datetime import datetime,timezone
from pathlib import Path
def run(folder=Path("v18_source_expansion")):
    raw=(folder/"openligadb_bl1.json").read_bytes()
    report=json.loads((folder/"report.json").read_text())
    source=next(r for r in report["sources"] if r["source"]=="OpenLigaDB")
    digest=hashlib.sha256(raw).hexdigest()
    if digest!=source["sha256"]:raise ValueError("hash mismatch")
    rows=json.loads(raw); seen=set();counts={}
    with sqlite3.connect(folder/"openligadb.sqlite") as db:
        db.execute("CREATE TABLE IF NOT EXISTS fixtures (match_id INTEGER PRIMARY KEY, league_id INTEGER, kickoff_utc TEXT, home_id INTEGER, away_id INTEGER, home_name TEXT, away_name TEXT, status TEXT, observed_at TEXT, raw_hash TEXT)")
        for m in rows:
            mid=m["matchID"];h=m["team1"];a=m["team2"]
            if type(mid)!=int or mid in seen or h["teamId"]==a["teamId"]:raise ValueError("identity conflict")
            seen.add(mid)
            dt=datetime.fromisoformat(m["matchDateTimeUTC"].replace("Z","+00:00"))
            if dt.tzinfo is None:dt=dt.replace(tzinfo=timezone.utc)
            dt=dt.astimezone(timezone.utc)
            observed=datetime.fromisoformat(report["collected_at"])
            status="FINISHED_SCORE_PENDING" if m["matchIsFinished"] is True and dt<=observed else "FUTURE_CANDIDATE" if m["matchIsFinished"] is False and dt>observed else "UNRESOLVED"
            db.execute("INSERT OR REPLACE INTO fixtures VALUES (?,?,?,?,?,?,?,?,?,?)",(mid,m["leagueId"],dt.isoformat(),h["teamId"],a["teamId"],h["teamName"],a["teamName"],status,report["collected_at"],digest))
            counts[status]=counts.get(status,0)+1
        if db.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise ValueError("integrity")
    result={"counts":counts,"source":"OpenLigaDB","license":"ODbL-1.0","attribution":"Data from OpenLigaDB (www.openligadb.de), licensed under ODbL 1.0","formal_eligible":False}
    (folder/"openligadb_normalized_report.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
if __name__=="__main__":run()
