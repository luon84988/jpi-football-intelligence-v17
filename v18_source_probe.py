"""Bounded public-source diagnostic; access is not reuse authorization."""
import json,time,hashlib
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from pathlib import Path

SOURCES={
"500":"https://trade.500.com/jczq/",
"okooo":"https://www.okooo.com/jingcai/",
"sporttery":"https://www.sporttery.cn/",
"openfootball":"https://raw.githubusercontent.com/openfootball/football.json/master/2025-26/en.1.json",
}
def probe(name,url):
    r={"source":name,"url":url,"collected_at":datetime.now(timezone.utc).isoformat(),"reuse_permission":"UNVERIFIED","fixture_verified":False}
    start=time.monotonic()
    try:
        with urlopen(Request(url,headers={"User-Agent":"JPi-Research-Diagnostic/1.0"}),timeout=15) as response:
            raw=response.read(2000001)
            r.update(http_status=response.status,final_url=response.geturl(),content_type=response.headers.get("Content-Type"),bytes_read=len(raw),sha256=hashlib.sha256(raw).hexdigest(),truncated=len(raw)>2000000,status="REACHABLE_NOT_VALIDATED")
    except HTTPError as e:
        r.update(http_status=e.code,status="HTTP_ERROR")
    except Exception as e:
        r.update(status="NETWORK_ERROR",error=type(e).__name__)
    r["elapsed_seconds"]=round(time.monotonic()-start,3)
    return r
if __name__=="__main__":
    out=Path("v18_data_diagnostics");out.mkdir(exist_ok=True)
    (out/"report.json").write_text(json.dumps([probe(k,v) for k,v in SOURCES.items()],indent=2))
