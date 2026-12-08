"""Probe public-domain tournament repositories and independent free API; isolate licenses."""
import subprocess,tempfile,json,hashlib
from pathlib import Path
from urllib.request import urlopen,Request
from datetime import datetime,timezone
def run():
    out=Path("v18_source_expansion");out.mkdir(exist_ok=True)
    reports=[]
    for name in ("world","worldcup.json","champions-league","euro.json"):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                subprocess.run(["git","clone","--depth","1","--filter=blob:none","--no-checkout","https://github.com/openfootball/"+name+".git",tmp],check=True,timeout=90)
                sha=subprocess.check_output(["git","-C",tmp,"rev-parse","HEAD"],text=True).strip()
                paths=subprocess.check_output(["git","-C",tmp,"ls-tree","-r","--name-only","HEAD"],text=True).splitlines()
                reports.append({"source":name,"commit":sha,"files":len(paths),"data_paths":[p for p in paths if p.endswith((".json",".txt",".csv"))],"status":"DISCOVERED","license":"PUBLIC_DOMAIN_REVIEWED"})
        except Exception as e:reports.append({"source":name,"status":"FAILED","error":str(e)[:200]})
    for league in ("bl1","bl2"):
        try:
            url="https://api.openligadb.de/getmatchdata/"+league+"/2026"
            with urlopen(Request(url,headers={"User-Agent":"JPi research source probe"}),timeout=30) as r:raw=r.read(8000001)
            if len(raw)>8000000:raise ValueError("oversized")
            rows=json.loads(raw)
            if not isinstance(rows,list) or not rows:raise ValueError("empty data")
            dates=[m["matchDateTimeUTC"] for m in rows if m.get("matchIsFinished") is True and m.get("matchDateTimeUTC")]
            (out/("openligadb_"+league+".json")).write_bytes(raw)
            reports.append({"source":"OpenLigaDB","league":league,"url":url,"records":len(rows),"finished":len(dates),"latest_finished":max(dates,default=None),"sha256":hashlib.sha256(raw).hexdigest(),"status":"QUARANTINED","license":"ODbL_REVIEW_REQUIRED"})
        except Exception as e:reports.append({"source":"OpenLigaDB","league":league,"status":"FAILED","error":str(e)[:200]})
    (out/"report.json").write_text(json.dumps({"collected_at":datetime.now(timezone.utc).isoformat(),"sources":reports,"formal_eligible":False},indent=2))
    for r in reports:
        print(json.dumps({k:v for k,v in r.items() if k!="data_paths"}))
        if "data_paths" in r:
            print(json.dumps({"source":r["source"],"json_paths":[p for p in r["data_paths"] if p.endswith(".json")],"text_examples":[p for p in r["data_paths"] if p.endswith(".txt")][:20]}))
    if any(r["status"]=="FAILED" for r in reports):raise SystemExit(1)
if __name__=="__main__":run()
