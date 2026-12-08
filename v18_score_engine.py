"""Research score distribution; rates are supplied, not fitted."""
import math

def score_grid(home, away, rho=0.0, tolerance=1e-10):
    if not all(math.isfinite(x) for x in (home,away,rho,tolerance)) or not (0 < home <= 30 and 0 < away <= 30 and 1e-14 <= tolerance <= 1e-3):
        raise ValueError("invalid rates or tolerance")
    tau={(0,0):1-home*away*rho,(0,1):1+home*rho,(1,0):1+away*rho,(1,1):1-rho}
    if min(tau.values()) < 0:
        raise ValueError("negative Dixon-Coles correction")
    def marginal(rate):
        p=[math.exp(-rate)]
        while len(p)<2 or 1-math.fsum(p)>tolerance/2:
            p.append(p[-1]*rate/len(p))
            if len(p)>500:
                raise ArithmeticError("tail convergence failed")
        return p
    h,a=marginal(home),marginal(away)
    grid={(i,j):x*y*tau.get((i,j),1) for i,x in enumerate(h) for j,y in enumerate(a)}
    mass=math.fsum(grid.values())
    if abs(1-mass)>tolerance+1e-14:
        raise ArithmeticError("excess tail mass")
    outcomes={k:math.fsum(p for (i,j),p in grid.items() if ("H" if i>j else "A" if i<j else "D")==k) for k in ("H","D","A")}
    return {"grid":grid,"outcomes":outcomes,"omitted_mass":max(0,1-mass),"status":"RESEARCH_ONLY"}
