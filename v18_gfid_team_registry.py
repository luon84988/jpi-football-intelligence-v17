"""Build a strictly source-scoped team candidate registry and explain profile/registry differences."""
import json,sqlite3,hashlib
from pathlib import Path

def run(folder=Path("v18_global")):
    manifest=json.loads((folder/"manifest.json").read_text())
    commit=manifest["source_commit"]
    profiles=json.loads((folder/"team_profiles.json").read_text()).get("profiles",[])
    profile_map={(p.get("country"),p.get("raw_name")):p for p in profiles}
    with sqlite3.connect(folder/"gfid.sqlite") as db:
        # Derive candidates from current-commit eligible observations, never from the
        # append-across-runs team_candidates cache.
        rows=db.execute("""SELECT DISTINCT substr(competition,1,instr(competition,'.')-1) AS country_code, raw_name
          FROM (
            SELECT competition,home_raw AS raw_name FROM observations
             WHERE source_commit=? AND substr(competition,-2) IN ('.1','.2')
            UNION
            SELECT competition,away_raw AS raw_name FROM observations
             WHERE source_commit=? AND substr(competition,-2) IN ('.1','.2')
          )
          WHERE raw_name IS NOT NULL AND trim(raw_name)<>'' 
          ORDER BY country_code,raw_name""",(commit,commit)).fetchall()
        stats=db.execute("""SELECT country_code,raw_name,COUNT(*),COUNT(DISTINCT competition),MIN(match_date),MAX(match_date)
          FROM (
            SELECT substr(competition,1,instr(competition,'.')-1) AS country_code,competition,match_date,home_raw AS raw_name
              FROM observations WHERE source_commit=? AND substr(competition,-2) IN ('.1','.2')
            UNION ALL
            SELECT substr(competition,1,instr(competition,'.')-1),competition,match_date,away_raw
              FROM observations WHERE source_commit=? AND substr(competition,-2) IN ('.1','.2')
          )
          WHERE raw_name IS NOT NULL AND trim(raw_name)<>''
          GROUP BY country_code,raw_name""",(commit,commit)).fetchall()
    stat_map={(x[0],x[1]):x[2:] for x in stats}
    records=[]
    for country,name in rows:
        count,comps,first,last=stat_map[(country,name)]
        p=profile_map.get((country,name),{})
        candidate=hashlib.sha256(json.dumps(["source-candidate",commit,country,name],ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
        records.append({"candidate_team_id":candidate,"country_code":country,"source_name":name,
          "aliases":[],"observation_count":count,"competition_count":comps,"first_seen":first,"last_seen":last,
          "history":p.get("history"),"recent8":p.get("recent8"),"identity_status":"UNVERIFIED_CANDIDATE",
          "canonical_team_id":None,"evidence":{"source_commit":commit,
          "manifest_sha256":hashlib.sha256((folder/"manifest.json").read_bytes()).hexdigest()},
          "profile_match":bool(p),"formal_eligible":False})
    profile_keys=set(profile_map)
    registry_keys={(c,n) for c,n in rows}
    report={"source_commit":commit,"profile_count":len(profiles),"registry_candidate_count":len(records),
      "matched_profile_count":len(profile_keys & registry_keys),
      "profile_without_current_registry":sorted([list(x) for x in profile_keys-registry_keys]),
      "registry_without_profile":sorted([list(x) for x in registry_keys-profile_keys]),
      "difference_explanation_required":len(profile_keys ^ registry_keys),
      "certified_team_count":0,"formal_eligible":False}
    out={"schema_version":"0.2","source_commit":commit,"teams":records,
      "certified_team_count":0,"candidate_team_count":len(records),"formal_eligible":False}
    (folder/"team_identity_registry.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
    (folder/"team_registry_reconciliation.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":run()
