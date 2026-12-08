"""Validate official entity evidence intake; empty registry is valid and certifies zero entities."""
import json,re
from pathlib import Path
REQUIRED=set(["evidence_record_id","entity_type","source_id","source_record_id","official_entity_id","official_name","jurisdiction","source_url","captured_at_utc","snapshot_sha256","license_status","review_status"])
def validate(path=Path("v18_global/official_entity_evidence.json")):
 d=json.loads(path.read_text()); seen=set()
 for r in d["records"]:
  miss=REQUIRED-set(r)
  if miss:raise ValueError(f"missing fields: {sorted(miss)}")
  if r["evidence_record_id"] in seen:raise ValueError("duplicate evidence record")
  seen.add(r["evidence_record_id"])
  if r["entity_type"] not in d["entity_types"]:raise ValueError("unknown entity type")
  if not r["source_url"].startswith("https://"):raise ValueError("source URL must be HTTPS")
  if not re.fullmatch(r"[a-f0-9]{64}",r["snapshot_sha256"]):raise ValueError("invalid snapshot SHA256")
  if r["review_status"]=="VERIFIED" and (not r["official_entity_id"] or r["license_status"]=="PENDING"):raise ValueError("verified record lacks ID or license review")
 verified=sum(r["review_status"]=="VERIFIED" for r in d["records"])
 print({"evidence_records":len(d["records"]),"verified_records":verified,"canonical_entities_certifiable":0 if not d["records"] else verified,"formal_eligible":False})
if __name__=="__main__":validate()
