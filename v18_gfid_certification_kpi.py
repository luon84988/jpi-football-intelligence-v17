"""Calculate GFID certification KPIs strictly from auditable evidence; candidates never count."""
import hashlib,json
from pathlib import Path
ALLOWED_LICENSE={"PUBLIC_TERMS_REVIEWED","LICENSED"}
def calculate(root=Path("v18_global")):
    evidence=json.loads((root/"official_entity_evidence.json").read_text())
    by_entity={}
    for row in evidence.get("records",[]):
        if row.get("review_status")!="VERIFIED": continue
        key=(row.get("entity_type"),row.get("official_entity_id"))
        by_entity.setdefault(key,[]).append(row)
    certified={"team":set(),"match":set()}
    for (kind,official_id),rows in by_entity.items():
        sources={r.get("source_id") for r in rows if r.get("source_id")}
        hashes={r.get("snapshot_sha256") for r in rows if r.get("snapshot_sha256")}
        reviewer_ids={r.get("reviewer_id") for r in rows if r.get("reviewer_id")}
        complete=all(r.get("official_name") and r.get("source_record_id") and r.get("source_url","").startswith("https://") and len(r.get("snapshot_sha256",""))==64 and r.get("license_status") in ALLOWED_LICENSE for r in rows)
        if official_id and len(sources)>=2 and len(hashes)>=2 and len(reviewer_ids)>=2 and complete:
            if kind in {"team","club"}: certified["team"].add(official_id)
            elif kind=="match": certified["match"].add(official_id)
    total=len(evidence.get("records",[]))
    eligible=sum(1 for r in evidence.get("records",[]) if r.get("review_status")=="VERIFIED")
    report={"schema_version":"1.0","source_file":"official_entity_evidence.json","source_sha256":hashlib.sha256((root/"official_entity_evidence.json").read_bytes()).hexdigest(),"formal_certified_teams":len(certified["team"]),"formal_certified_matches":len(certified["match"]),"evidence_completeness_pct":round(100*eligible/total,2) if total else 0.0,"evidence_record_count":total,"verified_evidence_records":eligible,"certification_rule":"At least two distinct sources, two distinct snapshot hashes, two reviewer IDs, official ID, HTTPS source URLs, complete fields, and approved rights status. Candidate registries are excluded.","candidate_counts_excluded":True}
    (root/"certification_kpi.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":calculate()
