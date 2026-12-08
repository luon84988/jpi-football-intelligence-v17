"""Opponent-adjusted venue attack/defense via regularized Poisson fitting."""
import math
from v18_research_baseline import history_asof,utc_time
from v18_score_engine import score_grid

def fit(rows,league,cutoff,half_life=365,prior=8,iterations=30):
    if min(half_life,prior,iterations)<=0: raise ValueError("invalid parameters")
    hist=[r for r in history_asof(rows,cutoff) if r.league==league]
    if not hist: raise ValueError("no history")
    obs=[(r,2**(-max(0,(utc_time(cutoff)-utc_time(r.kickoff)).total_seconds()/86400)/half_life)) for r in hist]
    total=sum(w for r,w in obs)
    means=[(sum(w*r.home_goals for r,w in obs)+1.5)/(total+1),(sum(w*r.away_goals for r,w in obs)+1)/(total+1)]
    teams=sorted({t for r in hist for t in (r.home,r.away)})
    a=[{t:1. for t in teams} for _ in range(2)]
    d=[{t:1. for t in teams} for _ in range(2)]
    for i in range(2):
        games=[(r.home if i==0 else r.away,r.away if i==0 else r.home,r.home_goals if i==0 else r.away_goals,w) for r,w in obs]
        for _ in range(iterations):
            for t in teams:
                a[i][t]=(prior*means[i]+sum(w*g for h,v,g,w in games if h==t))/(prior*means[i]+sum(w*means[i]*d[i][v] for h,v,g,w in games if h==t))
            for t in teams:
                d[i][t]=(prior*means[i]+sum(w*g for h,v,g,w in games if v==t))/(prior*means[i]+sum(w*means[i]*a[i][h] for h,v,g,w in games if v==t))
    return {"means":means,"teams":{t:{"home_attack":a[0][t],"away_defense":d[0][t],"away_attack":a[1][t],"home_defense":d[1][t]} for t in teams},"status":"EXPLORATORY_ONLY"}

def predict_venue(model,home,away):
    h=model["teams"][home]; a=model["teams"][away]
    return score_grid(model["means"][0]*h["home_attack"]*a["away_defense"],model["means"][1]*a["away_attack"]*h["home_defense"])
