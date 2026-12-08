"""Validate FIFA confederation reference seed without inventing member-association rows."""
import json
from pathlib import Path
EXPECTED={"AFC","CAF","CONCACAF","CONMEBOL","OFC","UEFA"}
def validate(path=Path("v18_global/confederation_registry.json")):
 d=json.loads(path.read_text());ids=[x["confederation_id"] for x in d["confederations"]]
 if set(ids)!=EXPECTED or len(ids)!=6:raise ValueError("confederation directory must contain exactly six FIFA confederations")
 if d["expected_member_association_count"]!=211:raise ValueError("unexpected FIFA member association count")
 if d["member_associations"]:raise ValueError("member association rows require captured official evidence before population")
 print({"confederations":len(ids),"expected_member_associations":211,"captured_member_associations":0,"formal_eligible":False})
if __name__=="__main__":validate()
