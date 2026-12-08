"""Walk-forward research evaluation on supplied historical results."""
import math
from v18_research_baseline import freeze,utc_time,baseline,elo,davidson
from v18_goal_rates import predict

def evaluate(rows,start,end,min_history=30):
    rows=list(rows)
    snapshot,_=freeze(rows)
    lo,hi=utc_time(start),utc_time(end)
    if lo>=hi or min_history<1:
        raise ValueError("invalid evaluation window")
    metrics={m:{"log_loss":0.0,"brier":0.0,"rps":0.0} for m in ("B0","B1","B2_POISSON")}
    n=0
    skipped=0
    for r in sorted(rows,key=lambda x:(utc_time(x.kickoff),x.match_id)):
        if not lo<=utc_time(r.kickoff)<hi:
            continue
        history=[x for x in rows if utc_time(x.available_at)<utc_time(r.kickoff)]
        league=[x for x in history if x.league==r.league]
        if len(league)<min_history:
            skipped+=1
            continue
        ratings=elo(history,r.kickoff)
        if r.home not in ratings or r.away not in ratings:
            skipped+=1
            continue
        predictions={"B0":baseline(history,r.league,r.kickoff)["probabilities"],
                     "B1":davidson(ratings[r.home],ratings[r.away]),
                     "B2_POISSON":predict(history,r.league,r.home,r.away,r.kickoff)["outcomes"]}
        for model,p in predictions.items():
            total=sum(p.values())
            p={k:v/total for k,v in p.items()}
            y={k:float(k==r.outcome) for k in ("H","D","A")}
            metrics[model]["log_loss"]-=math.log(max(p[r.outcome],1e-15))
            metrics[model]["brier"]+=sum((p[k]-y[k])**2 for k in y)
            metrics[model]["rps"]+=((p["H"]-y["H"])**2+(p["H"]+p["D"]-y["H"]-y["D"])**2)/2
        n+=1
    return {"snapshot_id":snapshot,"start":start,"end":end,"n":n,"skipped":skipped,
            "metrics":{m:{k:v/n if n else None for k,v in d.items()} for m,d in metrics.items()},
            "status":"RESEARCH_ONLY"}
