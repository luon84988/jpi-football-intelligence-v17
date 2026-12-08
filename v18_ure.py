"""URE exploratory features, not a trained classifier."""
import math

def features(home_rating, away_rating, elo_probs, score_probs, min_gap=100.0):
    if not all(math.isfinite(x) for x in (home_rating,away_rating,min_gap)) or min_gap<=0:
        raise ValueError("invalid rating or gap")
    keys=("H","D","A")
    def normalize(p):
        v=[p[k] for k in keys]
        if any(not math.isfinite(x) or x<0 for x in v) or abs(sum(v)-1)>1e-6:
            raise ValueError("invalid probability vector")
        return [x/sum(v) for x in v]
    p,q=normalize(elo_probs),normalize(score_probs)
    mid=[(a+b)/2 for a,b in zip(p,q)]
    js=sum(x*math.log(x/m) for v in (p,q) for x,m in zip(v,mid) if x>0)/2
    gap=home_rating-away_rating
    favorite="H" if gap>=min_gap else "A" if gap<=-min_gap else None
    i=keys.index(favorite) if favorite else None
    return {"favorite":favorite,"rating_gap":gap,"js_divergence_nats":js,
            "elo_nonwin":1-p[i] if favorite else None,
            "score_nonwin":1-q[i] if favorite else None,
            "elo_upset":p[2-i] if favorite else None,
            "score_upset":q[2-i] if favorite else None,
            "draw_probability":q[1],"status":"EXPLORATORY_ONLY"}

def labels(frozen_features,outcome):
    if outcome not in ("H","D","A"): raise ValueError("invalid outcome")
    f=frozen_features["favorite"]
    if f is None: return {"U2":None,"U3":None}
    return {"U2":int(outcome!=f),"U3":int(outcome not in (f,"D"))}
