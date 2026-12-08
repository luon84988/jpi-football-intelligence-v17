"""Conservative tournament normalization: explicit FT only; preserve ambiguous scores."""
import json,sqlite3,hashlib,re
from datetime import date,datetime
from pathlib import Path
def pair(v):
    return isinstance(v,list) and len(v)==2 and all(type(x)==int and x>=0 for x in v)
def run(folder=Path("v18_source_expansion")):
    root=folder/"tournaments"
    asof=datetime.fromisoformat(json.loads((folder/"report.json").read_text())["collected_at"]).date()
    counts={}; details={}; future=[]
    with sqlite3.connect(root/"tournaments.sqlite") as db:
        db.execute("CREATE TABLE IF NOT EXISTS observations (source TEXT, path TEXT, raw_hash TEXT, row_index INTEGER, match_date TEXT, home TEXT, away TEXT, round TEXT, score_json TEXT, ft_home INTEGER, ft_away INTEGER, status TEXT, PRIMARY KEY(source,path,raw_hash,row_index))")
        for d in json.loads((root/"manifest.json").read_text()):
            raw=(root/(d["source"]+"__"+d["path"].replace("/","__"))).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=d["sha256"]:raise ValueError("hash mismatch")
            rows=json.loads(raw)["matches"]
            if len(rows)!=d["match_count"]:raise ValueError("count mismatch")
            for i,m in enumerate(rows):
                h,a=m.get("team1"),m.get("team2");score=m.get("score");ft=None
                try:day=date.fromisoformat(m["date"])
                except (KeyError,TypeError,ValueError):day=None
                if day and day<date(2020,1,1):status="OUT_OF_SCOPE_DATE"
                elif not day or not all(isinstance(x,str) and x.strip() for x in (h,a)) or h==a:status="INVALID_IDENTITY"
                elif any(re.fullmatch(r"[A-Z][0-9]+|[0-9]+[A-Z]|(?:W|L)\d+|TBD",x,re.I) for x in (h,a)):status="PLACEHOLDER"
                elif day>asof:status="FUTURE_IDENTITY_UNVERIFIED" if not score else "FUTURE_SCORE_CONFLICT"
                elif isinstance(score,dict) and pair(score.get("ft")):status="EXPLICIT_FT_REPORTED";ft=score["ft"]
                elif pair(score):status="AMBIGUOUS_SCORE_ARRAY"
                else:status="UNRESOLVED"
                db.execute("INSERT OR IGNORE INTO observations VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",(d["source"],d["path"],d["sha256"],i,day.isoformat() if day else None,h,a,m.get("round"),json.dumps(score),*(ft or [None,None]),status))
                counts[status]=counts.get(status,0)+1
                key=d["path"]
                bucket=details.setdefault(key,{})
                bucket[status]=bucket.get(status,0)+1
                if status=="FUTURE_IDENTITY_UNVERIFIED":future.append({"path":key,"home":h,"away":a,"date":day.isoformat()})
        if db.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise ValueError("integrity")
        if db.execute("SELECT count(*) FROM observations").fetchone()[0]!=sum(counts.values()):raise ValueError("count mismatch")
    result={"counts":counts,"by_dataset":details,"future_identity_review":future,"formal_eligible":False,"strict_pit":False}
    (root/"normalized_report.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
if __name__=="__main__":run()
