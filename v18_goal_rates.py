"""Research-only smoothed league/team goal-rate estimator."""
from v18_research_baseline import history_asof
from v18_score_engine import score_grid
import math

def estimate(rows, league, home, away, cutoff, prior=8.0):
    if home == away or not math.isfinite(prior) or prior <= 0:
        raise ValueError("invalid fixture or prior")
    hist=[r for r in history_asof(rows,cutoff) if r.league==league]
    if not hist:
        raise ValueError("no eligible league history")
    n=len(hist)
    # Positive weak prior avoids zero denominators in small samples.
    mh=(sum(r.home_goals for r in hist)+1.5)/(n+1)
    ma=(sum(r.away_goals for r in hist)+1.0)/(n+1)
    h=[r for r in hist if r.home==home]
    a=[r for r in hist if r.away==away]
    ha=(sum(r.home_goals for r in h)+prior*mh)/(len(h)+prior)/mh
    hd=(sum(r.away_goals for r in h)+prior*ma)/(len(h)+prior)/ma
    aa=(sum(r.away_goals for r in a)+prior*ma)/(len(a)+prior)/ma
    ad=(sum(r.home_goals for r in a)+prior*mh)/(len(a)+prior)/mh
    return {"home_rate":mh*ha*ad,"away_rate":ma*aa*hd,
            "league_n":n,"home_n":len(h),"away_n":len(a),"status":"RESEARCH_ONLY"}

def predict(rows,league,home,away,cutoff,prior=8.0,rho=0.0):
    rates=estimate(rows,league,home,away,cutoff,prior)
    return {**rates,**score_grid(rates["home_rate"],rates["away_rate"],rho)}
