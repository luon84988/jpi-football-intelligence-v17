"""Acquire pinned tournament JSON, retain raw evidence and inspect schema before normalization."""
import json,re,hashlib
from pathlib import Path
from urllib.request import urlopen,Request
def run(folder=Path("v18_source_expansion")):
    report=json.loads((folder/"report.json").read_text())
    out=folder/"tournaments";out.mkdir(exist_ok=True)
    results=[]
    for source in report["sources"]:
        name=source["source"]
        if name not in ("worldcup.json","euro.json"):continue
        for path in source["data_paths"]:
            if not re.fullmatch(r"\d{4}/(?:worldcup|clubworldcup|euro)\.json",path):continue
            if int(path.split('/')[0])<2020:continue
            url=f"https://raw.githubusercontent.com/openfootball/{name}/{source['commit']}/{path}"
            with urlopen(Request(url,headers={"User-Agent":"JPi research"}),timeout=30) as r:raw=r.read(8000001)
            if len(raw)>8000000:raise ValueError("oversized")
            data=json.loads(raw)
            target=out/(name+"__"+path.replace("/","__"));target.write_bytes(raw)
            rows=data.get("matches",[]) if isinstance(data,dict) else []
            results.append({"source":name,"path":path,"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"root_keys":list(data) if isinstance(data,dict) else [],"match_count":len(rows),"first_match":rows[0] if rows else None,"formal_eligible":False})
    if not results:raise ValueError("no tournament datasets")
    (out/"manifest.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
    for r in results:print(json.dumps(r,ensure_ascii=False))
if __name__=="__main__":run()
