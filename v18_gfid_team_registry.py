"""Build current-revision, scope-aligned team candidates; never certify identities."""
import json,sqlite3,hashlib
from pathlib import Path
def country_code_from_competition(competition):\n    return competition.split(".",1)[0]\n\ndef run(folder=Path("v18_global")):
    manifest=json.loads((folder/"manifest.json").read_text());commit=manifest["source_commit"]
    profiles=json.loads((folder/"team_profiles.json").read_text()).get("profiles",[])
    profile_map={(p["country"],p["raw_name"]):p for p in profiles}
    with sqlite3.connect(folder/"gfid.sqlite") as db:
        rows=db.execute("""SELECT competition,home_raw,away_raw,COUNT(*) AS n,COUNT(DISTINCT dataset),MIN(match_date),MAX(match_date)
          FROM observations WHERE source_commit=? AND substr(competition,-2) IN ('.1','.2')
          GROUP BY competition,home_raw,away_raw ORDER BY competition,home_raw,away_raw""",(commit,)).fetchall()
    teams={}
    for comp,h,a,n,ds,first,last in rows:
        country=comp.split(".")[0]
        for name in (h,a):
            x=teams.setdefault((country,name),{"observation_count":0,"competitions":set(),"first_seen":first,"last_seen":last,"datasets":set()})
            x["observation_count"]+=n;x["competitions"].add(comp);x["datasets"].update([ds])
            x["first_seen"]=min(filter(None,[x["first_seen"],first]),default=None)
            x["last_seen"]=max(filter(None,[x["last_seen"],last]),default=None)
    records=[]
    for (country,name),x in sorted(teams.items()):
        p=profile_map.get((country,name),{})
        candidate=hashlib.sha256(json.dumps(["source-candidate",commit,country,name],ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
        records.append({"candidate_team_id":candidate,"country_code":country,"source_name":name,"aliases":[],"observation_count":x["observation_count"],"competition_count":len(x["competitions"]),"first_seen":x["first_seen"],"last_seen":x["last_seen"],"history":p.get("history"),"recent8":p.get("recent8"),"identity_status":"UNVERIFIED_CANDIDATE","canonical_team_id":None,"evidence":{"source_commit":commit,"manifest_sha256":hashlib.sha256((folder/"manifest.json").read_bytes()).hexdigest()},"formal_eligible":False})
    out={"schema_version":"0.2","source_commit":commit,"scope":"current source revision; competitions ending .1 or .2 only","teams":records,"certified_team_count":0,"candidate_team_count":len(records),"formal_eligible":False}
    (folder/"team_identity_registry.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
    print(json.dumps({"candidate_team_count":len(records),"profile_count":len(profiles),"same_count_as_profiles":len(records)==len(profiles),"certified_team_count":0,"formal_eligible":False}))
if __name__=="__main__":run()
