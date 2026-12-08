"""Generate exploratory frozen URE samples from historical results."""
from v18_research_baseline import freeze,utc_time,elo,davidson
from v18_goal_rates import predict
from v18_ure import features,labels

def build_samples(rows,start,end,min_history=30,min_gap=100):
    rows=list(rows)
    snapshot,_=freeze(rows)
    lo,hi=utc_time(start),utc_time(end)
    if lo>=hi: raise ValueError("invalid window")
    samples=[]
    for r in sorted(rows,key=lambda x:(utc_time(x.kickoff),x.match_id)):
        if not lo<=utc_time(r.kickoff)<hi: continue
        hist=[x for x in rows if x.league==r.league and utc_time(x.available_at)<utc_time(r.kickoff)]
        if len(hist)<min_history: continue
        ratings=elo(hist,r.kickoff)
        if r.home not in ratings or r.away not in ratings: continue
        p=davidson(ratings[r.home],ratings[r.away])
        q=predict(hist,r.league,r.home,r.away,r.kickoff)["outcomes"]
        f=features(ratings[r.home],ratings[r.away],p,q,min_gap)
        if f["favorite"] is None: continue
        history_id,_=freeze(hist)
        samples.append({"match_id":r.match_id,"league":r.league,"cutoff":r.kickoff,
                        "history_snapshot":history_id,"features":f,"labels":labels(f,r.outcome)})
    return {"dataset_snapshot":snapshot,"min_gap":min_gap,"samples":samples,"status":"EXPLORATORY_ONLY"}
