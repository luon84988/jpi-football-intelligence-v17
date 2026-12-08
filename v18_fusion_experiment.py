"""Evaluate fixed fusion and URE ranking on archived historical inputs."""
import json,math
from pathlib import Path
from v18_openfootball import parse
from v18_research_baseline import utc_time,elo,davidson
from v18_goal_rates import predict
from v18_ure import features,labels
from v18_strength import ratings as dynamic_ratings
from v18_venue_strength import fit,predict_venue

def run(folder):
    folder=Path(folder)
    rows=[]
    for file in sorted(folder.glob("20??-??-??-*.json")):
        league=file.name.split("-")[2]
        if league not in ("en","es","de","it","fr"): raise ValueError("unknown league file")
        r,_=parse(file.read_bytes(),league,file.name)
        rows.extend(r)
    if not rows: raise ValueError("no archived input")
    result=[]
    for league in sorted({r.league for r in rows}):
        pool=[r for r in rows if r.league==league]
        for r in sorted(pool,key=lambda x:(utc_time(x.kickoff),x.match_id)):
            if not "2025"==r.kickoff[:4]: continue
            hist=[x for x in pool if utc_time(x.available_at)<utc_time(r.kickoff)]
            if len(hist)<30: continue
            ratings=elo(hist,r.kickoff)
            if r.home not in ratings or r.away not in ratings: continue
            p=davidson(ratings[r.home],ratings[r.away])
            dyn=dynamic_ratings(hist,r.kickoff)
            dp=davidson(dyn[r.home]["rating"],dyn[r.away]["rating"])
            control=davidson(dyn[r.home]["base_elo"],dyn[r.away]["base_elo"])
            q=predict(hist,league,r.home,r.away,r.kickoff)["outcomes"]
            q={k:v/sum(q.values()) for k,v in q.items()}
            venue=predict_venue(fit(hist,league,r.kickoff),r.home,r.away)["outcomes"]
            venue={k:v/sum(venue.values()) for k,v in venue.items()}
            f=features(ratings[r.home],ratings[r.away],p,q)
            result.append({"id":r.match_id,"league":league,"date":r.kickoff,"outcome":r.outcome,
                           "elo":p,"venue":venue,"dynamic":dp,"dynamic_control":control,"poisson":q,"fusion":{k:(p[k]+q[k])/2 for k in p},
                           "ure":f,"labels":labels(f,r.outcome)})
    if not result: raise ValueError("no evaluation samples")
    metrics={m:{"log_loss":sum(-math.log(max(r[m][r["outcome"]],1e-15)) for r in result)/len(result),
                "brier":sum(sum((r[m][k]-int(k==r["outcome"]))**2 for k in ("H","D","A")) for r in result)/len(result),
                "rps":sum(((r[m]["H"]-int(r["outcome"]=="H"))**2+(r[m]["H"]+r[m]["D"]-int(r["outcome"]!="A"))**2)/2 for r in result)/len(result),
                "accuracy":sum(max(r[m],key=r[m].get)==r["outcome"] for r in result)/len(result)} for m in ("elo","poisson","fusion","dynamic","dynamic_control","venue")}
    eligible=[r for r in result if r["ure"]["favorite"]]
    risk={}
    for feature in ("js_divergence_nats","elo_nonwin","score_nonwin"):
        top=sorted(eligible,key=lambda r:(-r["ure"][feature],r["id"]))[:max(1,math.ceil(len(eligible)*.2))]
        risk[feature]={"n":len(top),"U2_rate":sum(r["labels"]["U2"] for r in top)/len(top) if top else None}
    return {"status":"EXPLORATORY_ONLY","n":len(result),"metrics":metrics,"eligible":len(eligible),
            "U2_base":sum(r["labels"]["U2"] for r in eligible)/len(eligible) if eligible else None,"risk":risk,"samples":result}

if __name__=="__main__":
    report=run("v18_artifacts")
    Path("v18_artifacts/ure_report.json").write_text(json.dumps(report,indent=2))
