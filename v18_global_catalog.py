"""Discover available league datasets, not guessed filenames; archive coverage and raw hashes."""
import json, re, hashlib, subprocess, tempfile
from urllib.request import urlopen,Request
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
ROOT="https://api.github.com/repos/openfootball/football.json"
def get(url):
    with urlopen(Request(url,headers={"User-Agent":"JPi-Global-Research/1.0"}),timeout=30) as r:
        b=r.read(8000001)
        if len(b)>8000000: raise ValueError("oversized")
        return b
def run():
    out=Path("v18_global");out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["git","clone","--depth","1","--filter=blob:none","--no-checkout","https://github.com/openfootball/football.json.git",tmp],check=True,timeout=120)
        sha=subprocess.check_output(["git","-C",tmp,"rev-parse","HEAD"],text=True).strip()
        names=subprocess.check_output(["git","-C",tmp,"ls-tree","-r","--name-only","HEAD"],text=True).splitlines()
    entries={"tree":[{"type":"blob","path":name} for name in names]}
    paths=[x["path"] for x in entries["tree"] if x["type"]=="blob" and re.fullmatch(r"(202[2-6](?:-2[3-7])?)/[a-z]{2,3}\.[1-4]\.json",x["path"])]
    (out/"discovery.json").write_text(json.dumps({"source_commit":sha,"tree_count":len(entries["tree"]),"selected":paths,"examples":[x["path"] for x in entries["tree"][:100]]},indent=2))
    if not paths: raise ValueError("empty catalog")
    def collect(path):
        url="https://raw.githubusercontent.com/openfootball/football.json/"+sha+"/"+path
        try:
            raw=get(url);d=json.loads(raw);matches=d["matches"]
            if not isinstance(matches,list): raise ValueError("invalid matches")
            finished=sum(isinstance(m.get("score"),dict) and isinstance(m["score"].get("ft"),list) and len(m["score"]["ft"])==2 and all(type(g)==int and g>=0 for g in m["score"]["ft"]) for m in matches)
            teams=sorted({m[k] for m in matches for k in ("team1","team2") if isinstance(m.get(k),str)})
            (out/path.replace("/","__")).write_bytes(raw)
            return {"path":path,"url":url,"name":d.get("name"),"matches":len(matches),"finished":finished,"teams":teams,"sha256":hashlib.sha256(raw).hexdigest(),"status":"RESEARCH_RAW"}
        except Exception as e:return {"path":path,"url":url,"status":"FAILED","error":str(e)[:200]}
    with ThreadPoolExecutor(max_workers=4) as pool: rows=list(pool.map(collect,paths))
    (out/"manifest.json").write_text(json.dumps({"source_commit":sha,"collected_at":datetime.now(timezone.utc).isoformat(),"strict_pit":False,"formal_eligible":False,"datasets":rows},ensure_ascii=False,indent=2),encoding="utf-8")
    if any(r["status"]=="FAILED" for r in rows):raise SystemExit(1)
if __name__=="__main__":run()
