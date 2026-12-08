"""V18 research-only baseline. No odds or network dependencies."""
from dataclasses import dataclass
from datetime import datetime
from collections import Counter
from hashlib import sha256
import json
import math

def utc_time(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("timezone required")
    return t

@dataclass(frozen=True)
class Result:
    match_id: str
    league: str
    home: str
    away: str
    kickoff: str
    available_at: str
    home_goals: int
    away_goals: int
    source_url: str

    def validate(self):
        if not all(isinstance(x, str) and x.strip() for x in (self.match_id,self.league,self.home,self.away,self.source_url)):
            raise ValueError("missing identity or source")
        if self.home == self.away:
            raise ValueError("identical teams")
        if any(type(x) is not int or x < 0 for x in (self.home_goals,self.away_goals)):
            raise ValueError("invalid goals")
        if utc_time(self.available_at) <= utc_time(self.kickoff):
            raise ValueError("result available before or at kickoff")

    @property
    def outcome(self):
        return "H" if self.home_goals > self.away_goals else "A" if self.home_goals < self.away_goals else "D"

def freeze(rows):
    rows = list(rows)
    seen = set()
    for row in rows:
        row.validate()
        if row.match_id in seen:
            raise ValueError("duplicate match")
        seen.add(row.match_id)
    raw = json.dumps([vars(r) for r in sorted(rows,key=lambda r:r.match_id)],sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
    return sha256(raw).hexdigest(), raw

def history_asof(rows, cutoff):
    rows = list(rows)
    freeze(rows)
    t = utc_time(cutoff)
    return sorted((r for r in rows if utc_time(r.available_at) < t),key=lambda r:(utc_time(r.available_at),utc_time(r.kickoff),r.match_id))

def baseline(rows, league, cutoff):
    counts = Counter(r.outcome for r in history_asof(rows,cutoff) if r.league == league)
    n = sum(counts.values())
    return {"probabilities":{k:(counts[k]+1)/(n+3) for k in ("H","D","A")},"sample_size":n,"status":"RESEARCH_ONLY"}

def elo(rows, cutoff, k=20.0, home_advantage=60.0):
    if not math.isfinite(k) or k <= 0 or not math.isfinite(home_advantage):
        raise ValueError("invalid parameters")
    ratings = {}
    for r in history_asof(rows,cutoff):
        h,a = ratings.get(r.home,1500.0),ratings.get(r.away,1500.0)
        e = 1/(1+10**(-(h+home_advantage-a)/400))
        actual = {"H":1.0,"D":0.5,"A":0.0}[r.outcome]
        delta = k*(actual-e)
        ratings[r.home],ratings[r.away] = h+delta,a-delta
    return ratings

def davidson(home_rating,away_rating,home_advantage=60.0,draw_weight=0.7):
    if not all(math.isfinite(x) for x in (home_rating,away_rating,home_advantage,draw_weight)) or draw_weight <= 0:
        raise ValueError("invalid parameters")
    z = (home_rating+home_advantage-away_rating)*math.log(10)/800
    logits = (z,math.log(draw_weight),-z)
    m = max(logits)
    weights = [math.exp(x-m) for x in logits]
    return dict(zip(("H","D","A"),(x/sum(weights) for x in weights)))
