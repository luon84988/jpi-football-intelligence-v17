"""Quarantined fixture gateway. No unverified record can become a model input."""
import json,sqlite3,hashlib,re
from datetime import datetime,timedelta,timezone
from pathlib import Path
TZ=timezone(timedelta(hours=8))
def build(report,day,now):
    day=datetime.fromisoformat(day).date()
    if now.tzinfo is None: raise ValueError("timezone required")
    sources={}
    for name in ("500","okooo"):
        s=report[name]
        age=(now-datetime.fromisoformat(s["collected_at"])).total_seconds()
        if not 0<=age<=3600: raise ValueError("stale or future source")
        if s["status"]!="QUARANTINED_CANDIDATES": raise ValueError("source failed")
        sources[name]=s
    prefix="周"+"一二三四五六日"[day.weekday()]
    def index(rows):
        out={}
        for r in rows:
            if not re.fullmatch(prefix+r"\d{3}",r["number"]): continue
            if r["number"] in out: raise ValueError("duplicate lottery number")
            out[r["number"]]=r
        return out
    a=index([r for r in sources["500"]["records"] if r["sale_date"]==day.isoformat()])
    b=index(sources["okooo"]["records"])
    if not a: raise ValueError("empty daily fixtures")
    rows=[]
    for number,r in sorted(a.items()):
        kickoff=datetime.fromisoformat(r["date"]+"T"+r["time"]).replace(tzinfo=TZ)
        other=b.get(number)
        rows.append({"key":day.isoformat()+":"+number,"number":number,"kickoff":kickoff.isoformat(),"league":r["league"],"home_raw":r["home"],"away_raw":r["away"],"source_records":{"500":r,"okooo":other},"number_corroborated":other is not None,"identity_verified":False,"formal_eligible":False,"model_ready":False,"blockers":["TEAM_IDENTITY_UNVERIFIED","SOURCE_REUSE_UNVERIFIED","LOTTERY_COVERAGE_UNVERIFIED","HISTORICAL_FEATURE_JOIN_PENDING"]})
    return {"schema":"v18-gateway-1","sale_date":day.isoformat(),"status":"QUARANTINED","sources":{k:{f:v[f] for f in ("url","collected_at","raw_sha256")} for k,v in sources.items()},"records":rows,"unmatched_secondary":sorted(set(b)-set(a))}
def persist(snapshot,path):
    payload=json.dumps(snapshot,ensure_ascii=False,sort_keys=True)
    digest=hashlib.sha256(payload.encode()).hexdigest()
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS snapshots (digest TEXT PRIMARY KEY, payload TEXT NOT NULL)")
        db.execute("INSERT OR IGNORE INTO snapshots VALUES (?,?)",(digest,payload))
    return digest
if __name__=="__main__":
    now=datetime.now(TZ)
    p=Path("v18_fixture_candidates")
    snap=build(json.loads((p/"report.json").read_text(encoding="utf-8")),now.date().isoformat(),now)
    snap_id=persist(snap,p/"gateway.sqlite")
    (p/"gateway.json").write_text(json.dumps({"snapshot_id":snap_id,**snap},ensure_ascii=False,indent=2),encoding="utf-8")
