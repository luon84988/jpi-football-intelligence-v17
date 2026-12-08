"""Capture public official source bytes for evidentiary hashing; never bypass access controls."""
import hashlib,json,os,time,urllib.request,urllib.error
from pathlib import Path
SOURCES=[
 {"source_id":"BOCA_OFFICIAL_STATUTE","url":"https://www.bocajuniors.com.ar/club/estatuto","max_bytes":5_000_000},
 {"source_id":"AFA_AFFILIATED_CLUBS","url":"https://www.afa.com.ar/501/posts/clubes-afiliados-2025","max_bytes":8_000_000},
 {"source_id":"ARGENTINA_OFFICIAL_GAZETTE","url":"https://otslist.boletinoficial.gob.ar/ots/download/6c4e447ece8bdd22dc7b8d7460eea79a868f33a3b9f108849f62e5a34b2db932/0/","max_bytes":15_000_000},
]
ALLOWED={"www.bocajuniors.com.ar","www.afa.com.ar","otslist.boletinoficial.gob.ar"}
def capture(out=Path("v18_global/raw_capture")):
 out.mkdir(parents=True,exist_ok=True); results=[]
 for item in SOURCES:
  from urllib.parse import urlparse
  host=urlparse(item["url"]).hostname
  row={"source_id":item["source_id"],"url":item["url"],"captured_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"status":"PENDING","raw_sha256":None,"bytes":0,"content_type":None,"http_status":None,"error":None}
  if host not in ALLOWED:
   row.update(status="BLOCKED_HOST_NOT_ALLOWLISTED",error="Host not allowlisted");results.append(row);continue
  req=urllib.request.Request(item["url"],headers={"User-Agent":"JPi-GFID-EvidenceBot/1.0 (contact: repository maintainer; public-source archival)","Accept":"text/html,application/pdf,*/*"})
  try:
   with urllib.request.urlopen(req,timeout=25) as response:
    row["http_status"]=response.status;row["content_type"]=response.headers.get("Content-Type")
    final_host=urlparse(response.geturl()).hostname
    if final_host not in ALLOWED: raise ValueError("Redirect to non-allowlisted host blocked")
    data=response.read(item["max_bytes"]+1)
    if len(data)>item["max_bytes"]: raise ValueError("Response exceeds source-specific size cap")
    if not data: raise ValueError("Empty response body")
    digest=hashlib.sha256(data).hexdigest()
    ext=".pdf" if "pdf" in (row["content_type"] or "").lower() else ".bin"
    target=out/(item["source_id"]+ext);target.write_bytes(data)
    row.update(status="CAPTURED",raw_sha256=digest,bytes=len(data),stored_file=str(target),final_url=response.geturl())
  except Exception as exc:
   row.update(status="FAILED",error=type(exc).__name__+": "+str(exc)[:500])
  results.append(row)
 (out/"capture_manifest.json").write_text(json.dumps({"schema_version":"1.0","policy":"Public unauthenticated HTTP only; no CAPTCHA bypass, login, proxy rotation or rate-limit evasion. Captured source bytes are retained as a restricted workflow artifact pending rights review; this workflow does not grant reuse rights.","results":results},ensure_ascii=False,indent=2)+"\\n")
 print(json.dumps(results,ensure_ascii=False))
if __name__=="__main__":capture()
