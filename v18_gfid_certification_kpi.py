"""Report evidence completeness separately from formal certification; candidates never count."""
import hashlib,json
from pathlib import Path
ALLOWED_LICENSE={"PUBLIC_TERMS_REVIEWED","LICENSED"}
REQUIRED={"source_id","source_record_id","official_entity_id","official_name","jurisdiction","source_url","captured_at_utc","snapshot_sha256"}
def calculate(root=Path("v18_global")):
    evidence_path=root/"official_entity_evidence.json"
    evidence=json.loads(evidence_path.read_text())
    rows=evidence.get("records",[])
    by_entity={}
    for row in rows:
        if row.get("review_status")!="VERIFIED": continue
        key=(row.get("entity_type"),row.get("official_entity_id"))
        by_entity.setdefault(key,[]).append(row)
    certified={"team":set(),"match":set()}
    for (kind,official_id),group in by_entity.items():
        sources={x.get("source_id") for x in group if x.get("source_id")}
        hashes={x.get("snapshot_sha256") for x in group if x.get("snapshot_sha256")}
        reviewers={x.get("reviewer_id") for x in group if x.get("reviewer_id")}
        independent={x.get("independent_reviewer_id") for x in group if x.get("independent_reviewer_id")}
        complete=all(all(x.get(k) for k in REQUIRED) and x.get("raw_response_sha256") and x.get("license_status") in ALLOWED_LICENSE and x.get("reviewer_id") and x.get("independent_reviewer_id") for x in group) and any(x.get("identifier_directly_published") is True for x in group)
        if official_id and len(sources)>=2 and len(hashes)>=2 and len(reviewers|independent)>=2 and all(x.get("reviewer_id") != x.get("independent_reviewer_id") for x in group) and complete:
            if kind in {"team","club"}: certified["team"].add(official_id)
            elif kind=="match": certified["match"].add(official_id)
    checks=("source_id","source_record_id","official_entity_id","official_name","jurisdiction","source_url","captured_at_utc","snapshot_sha256","raw_response_sha256","license_review","reviewer_id","independent_reviewer_id")
    def passed(row,key):
        if key=="license_review": return row.get("license_status") in ALLOWED_LICENSE
        return bool(row.get(key))
    total_slots=len(rows)*len(checks)
    completed=sum(passed(row,key) for row in rows for key in checks)
    report={"schema_version":"1.1","source_file":"official_entity_evidence.json","source_sha256":hashlib.sha256(evidence_path.read_bytes()).hexdigest(),"formal_certified_teams":len(certified["team"]),"formal_certified_matches":len(certified["match"]),"evidence_completeness_pct":round(100*completed/total_slots,2) if total_slots else 0.0,"evidence_required_slots":total_slots,"evidence_completed_slots":completed,"evidence_record_count":len(rows),"verified_evidence_records":sum(x.get("review_status")=="VERIFIED" for x in rows),"pending_evidence_records":sum(x.get("review_status")=="PENDING_REVIEW" for x in rows),"certification_rule":"At least two distinct sources, at least one source directly publishes the official identifier, two distinct excerpt hashes, raw source bytes archived and hashed, approved reuse rights, and two distinct human reviewers. Corroborating sources need not repeat the legal identifier. Candidate registries are excluded.","candidate_counts_excluded":True}
    (root/"certification_kpi.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":calculate()
