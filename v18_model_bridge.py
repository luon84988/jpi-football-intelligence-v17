"""Research bridge: explicit identity mapping, historical joins, existing models."""
from v18_research_baseline import history_asof,elo,davidson,freeze,utc_time
from v18_goal_rates import predict

def assemble(fixture,history,registry,asof):
    cutoff=utc_time(asof)
    if cutoff>=utc_time(fixture["kickoff"]): raise ValueError("not pre-match")
    key=(fixture["league"],fixture["home_raw"],fixture["away_raw"])
    if key not in registry: raise ValueError("unmapped fixture")
    league,home,away=registry[key]
    if home==away: raise ValueError("same team")
    hist=[r for r in history_asof(history,asof) if r.league==league]
    if len(hist)<30: raise ValueError("insufficient league history")
    for team in (home,away):
        if sum(team in (r.home,r.away) for r in hist)<8: raise ValueError("insufficient team history")
    if sum(r.home==home for r in hist)<4 or sum(r.away==away for r in hist)<4: raise ValueError("insufficient venue history")
    ratings=elo(hist,asof)
    result=predict(hist,league,home,away,asof)
    grid=result["grid"] if "grid" in result else result.get("scores")
    if not isinstance(grid,dict): raise ValueError("missing score grid")
    return {"fixture_key":fixture["key"],"asof":asof,"league":league,"home":home,"away":away,"history_n":len(hist),"elo":davidson(ratings[home],ratings[away]),"poisson":result["outcomes"],"scores":[{"home":h,"away":a,"p":p} for (h,a),p in sorted(grid.items(),key=lambda x:-x[1])],"status":"RESEARCH_ONLY","formal_eligible":False}
