"""Experimental opponent-adjusted recent form, strictly historical inputs."""
import math
from v18_research_baseline import history_asof,utc_time

def ratings(rows,cutoff,k=20,home_advantage=60,half_life=180,recent_n=8,prior=8):
    if min(k,half_life,recent_n,prior)<=0: raise ValueError("invalid parameters")
    history=history_asof(rows,cutoff)
    state={}
    recent={}
    for r in history:
        h,a=r.home,r.away
        rh,ra=state.get(h,1500.),state.get(a,1500.)
        expected=1/(1+10**max(-20,min(20,(ra-rh-home_advantage)/400)))
        actual={"H":1.,"D":.5,"A":0.}[r.outcome]
        residual=actual-expected
        state[h]=rh+k*residual
        state[a]=ra-k*residual
        for team,err in ((h,residual),(a,-residual)):
            recent.setdefault(team,[]).append((r.kickoff,err))
    out={}
    for team,base in state.items():
        window=recent[team][-recent_n:]
        weights=[2**(-max(0,(utc_time(cutoff)-utc_time(t)).total_seconds()/86400)/half_life) for t,_ in window]
        residual=sum(w*e for w,(_,e) in zip(weights,window))/(prior+sum(weights))
        out[team]={"base_elo":base,"recent_adjustment":400*residual,"rating":base+400*residual,"recent_n":len(window),"effective_weight":sum(weights),"status":"EXPLORATORY_ONLY"}
    return out
