"""Validate official-source registry structure; never implies access or licensing approval."""
import json
from pathlib import Path
REQUIRED={"source_id","publisher","name","url","source_class","data_domains","availability","freshness","granularity","reuse_status","identity_use","limitations"}
def validate(p=Path("v18_global/official_reference_sources.json")):
 d=json.loads(p.read_text());ids=set()
 for s in d["sources"]:
  missing=REQUIRED-set(s)
  if missing:raise ValueError(f'{s.get("source_id")}: missing {sorted(missing)}')
  if s["source_id"] in ids:raise ValueError("duplicate source_id")
  ids.add(s["source_id"])
  if not s["url"].startswith("https://"):raise ValueError("non-HTTPS source URL")
  if not s["data_domains"] or not s["limitations"]:raise ValueError("missing scope/limitations")
  if s["reuse_status"] not in {"REVIEW_REQUIRED","WRITTEN_PERMISSION_OR_LICENSE_REQUIRED","TERMS_REVIEW_REQUIRED","RIGHTS_AND_TERMS_REVIEW_REQUIRED","PER_SOURCE_REVIEW_REQUIRED","VERIFY_REPOSITORY_LICENSE_PER_SNAPSHOT"}:raise ValueError("unsafe reuse status")
 if d["policy"]["no_unauthorized_scraping"] is not True:raise ValueError("policy weakened")
 print({"sources":len(ids),"validated":True,"approved_for_bulk_reuse":0,"api_access_confirmed":0})
if __name__=="__main__":validate()
