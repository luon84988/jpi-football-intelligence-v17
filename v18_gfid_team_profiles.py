"""Research-only team profiles; exclude ambiguous fixture groups and unresolved scores."""
import json,sqlite3
from collections import defaultdict,Counter
from pathlib import Path
from datetime import date,datetime
def stats(rows):
    n=len(rows); w=sum(r[1]>r[2] for r in rows); d=sum(r[1]==r[2] for r in rows)
    return {"played":n,"wins":w,"draws":d,"losses":n-w-d,"gf":sum(r[1] for r in rows),"ga":sum(r[2] for r in rows),"gf_per_match":sum(r[1] for r in rows)/n if n else None,"ga_per_match":sum(r[2] for r in rows)/n if n else None,"clean_sheet_rate":sum(r[2]==0 for r in rows)/n if n else None,"draw_rate":d/n if n else None}
def run(folder=Path("v18_global")):
    manifest=json.loads((folder/"manifest.json").read_text()); commit=manifest["source_commit"]; cutoff=datetime.fromisoformat(manifest["collected_at"]).date().isoformat()
    teams=defaultdict(list); exclusions=Counter()
    with sqlite3.connect(folder/"gfid.sqlite") as db:
        rows=db.execute("""SELECT o.competition,o.match_date,o.home_raw,o.away_raw,o.home_goals,o.away_goals,o.status,f.candidate_id,o.dataset,o.row_index FROM observations o LEFT JOIN fixture_candidates f ON o.source_commit=f.source_commit AND o.dataset=f.dataset AND o.row_index=f.row_index WHERE o.source_commit=? AND substr(o.competition,-2) IN ('.1','.2') AND o.match_date>='2020-01-01'""",(commit,)).fetchall()
        groups=Counter(r[7] for r in rows if r[7])
        for comp,day,h,a,g1,g2,status,fid,ds,idx in rows:
            country=comp.split(".")[0]; hk=(country,h); ak=(country,a)
            teams[hk];teams[ak]
            if not fid or groups[fid]!=1:exclusions["ambiguous_or_missing_identity"]+=1;continue
            if status!="RESULT_REPORTED" or day>=cutoff or not all(type(g)==int and g>=0 for g in (g1,g2)):exclusions["not_eligible_result"]+=1;continue
            teams[hk].append((day,g1,g2,"home",comp,ds,idx,a));teams[ak].append((day,g2,g1,"away",comp,ds,idx,h))
    profiles=[]
    for (country,name),matches in sorted(teams.items()):
        matches.sort(key=lambda r:(r[0],r[5],r[6]),reverse=True)
        recent=matches[:8]
        # Same-day ties at the boundary cannot establish chronological order.
        tie=len(matches)>8 and matches[7][0]==matches[8][0]
        profiles.append({"country":country,"raw_name":name,"history":stats(matches),"recent8":None if tie else stats(recent),"recent8_complete":len(recent)==8 and not tie,"recent_matches":None if tie else recent,"home":stats([r for r in matches if r[3]=="home"]),"away":stats([r for r in matches if r[3]=="away"]),"identity_verified":False,"formal_eligible":False})
    result={"source_commit":commit,"cutoff_date_exclusive":cutoff,"strict_pit":False,"formal_eligible":False,"profiles":profiles}
    (folder/"team_profiles.json").write_text(json.dumps(result,ensure_ascii=False))
    report={"profiles":len(profiles),"with_history":sum(p["history"]["played"]>0 for p in profiles),"complete_recent8":sum(p["recent8_complete"] for p in profiles),"eligible_matches":sum(p["history"]["played"] for p in profiles)//2,"excluded":dict(exclusions),"formal_eligible":False}
    (folder/"team_profile_report.json").write_text(json.dumps(report,indent=2));print(json.dumps(report))
if __name__=="__main__":run()
