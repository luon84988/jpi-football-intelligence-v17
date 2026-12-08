"""OpenFootball historical adapter. Date-only proxy, never strict PIT."""
from datetime import date,datetime,timedelta,timezone
from hashlib import sha256
import json
from v18_research_baseline import Result,freeze

def parse(raw,league,source_url):
    data=json.loads(raw)
    rows=[]
    missing=0
    for m in data["matches"]:
        score=m.get("score")
        if score is None:
            ft=None
        elif isinstance(score,dict):
            ft=score.get("ft")
        elif isinstance(score,list):
            # Ambiguous legacy score format: do not infer full-time semantics.
            missing+=1
            continue
        else:
            raise ValueError("unsupported score schema")
        if ft is None:
            missing+=1
            continue
        if not isinstance(ft,list) or len(ft)!=2:
            raise ValueError("invalid full-time score")
        day=date.fromisoformat(m["date"])
        # Synthetic date bucket, not actual kickoff or publication time.
        kickoff=datetime.combine(day,datetime.min.time(),timezone.utc)
        available=kickoff+timedelta(days=2)
        home,away=m["team1"],m["team2"]
        key=sha256(json.dumps([league,str(day),home,away],ensure_ascii=False).encode()).hexdigest()
        rows.append(Result(key,league,league+":"+home,league+":"+away,kickoff.isoformat(),available.isoformat(),ft[0],ft[1],source_url))
    snapshot,_=freeze(rows)
    return rows,{"raw_sha256":sha256(raw).hexdigest(),"normalized_sha256":snapshot,"finished":len(rows),"missing":missing,"time_quality":"DATE_PROXY_PLUS_2_DAYS","strict_pit":False,"status":"EXPLORATORY_ONLY"}
