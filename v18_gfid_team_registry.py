"""Build a source-scoped team candidate registry; certification requires independent evidence."""
import json,sqlite3,hashlib
from pathlib import Path
def run(folder=Path("v18_global")):
    manifest=json.loads((folder/"manifest.json").read_text());commit=manifest["source_commit"]
    profiles=json.loads((folder/"team_profiles.json").read_text()).get("profiles",[])
    profile_map={(p["country"],p["raw_name"]):p for p in profiles}
    with sqlite3.connect(folder/"gfid.sqlite") as db:
        rows=db.execute("""SELECT t.country_code,t.raw_name,COUNT(o.row_index),COUNT(DISTINCT o.competition),MIN(o.match_date),MAX(o.match_date) FROM team_candidates t LEFT JOIN observations o ON o.source_commit=? AND substr(o.competition,1,2)=t.country_code AND (o.home_raw=t.raw_name OR o.away_raw=t.raw_name) WHERE t.country_code IS NOT NULL GROUP BY t.country_code,t.raw_name ORDER BY t.country_code,t.raw_name""",(commit,)).fetchall()
    records=[]
    for country,name,count,comps,first,last in rows:
        p=profile_map.get((country,name),{})
        candidate=hashlib.sha256(json.dumps(["source-candidate",country,name],ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
        records.append({"candidate_team_id":candidate,"country_code":country,"source_name":name,"aliases":[],"observation_count":count,"competition_count":comps,"first_seen":first,"last_seen":last,"history":p.get("history"),"recent8":p.get("recent8"),"identity_status":"UNVERIFIED_CANDIDATE","canonical_team_id":None,"evidence":{"source_commit":commit,"manifest_sha256":hashlib.sha256((folder/"manifest.json").read_bytes()).hexdigest()},"formal_eligible":False})
    out={"schema_version":"0.1","source_commit":commit,"teams":records,"certified_team_count":0,"candidate_team_count":len(records),"formal_eligible":False}
    (folder/"team_identity_registry.json").write_text(json.dumps(out,ensure_ascii=False))
    print(json.dumps({"candidate_team_count":len(records),"certified_team_count":0,"formal_eligible":False}))
if __name__=="__main__":run()
