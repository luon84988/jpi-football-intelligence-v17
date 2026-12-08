"""Extract fixture candidates from observed HTML attributes; never certify lottery coverage."""
import json,hashlib
from html.parser import HTMLParser
from datetime import datetime,timezone
from urllib.request import Request,urlopen
from pathlib import Path
from v18_source_probe import SOURCES

FIELDS={
"500":("tr",{"id":"data-fixtureid","number":"data-matchnum","home":"data-homesxname","away":"data-awaysxname","date":"data-matchdate","time":"data-matchtime","league":"data-simpleleague","sale_date":"data-processdate"}),
"okooo":("div",{"id":"data-mid","number":"data-ordercn","home":"data-hname","away":"data-aname","time":"mtime","sale_end":"data-end"}),
}
class Parser(HTMLParser):
    def __init__(self,source):
        super().__init__(convert_charrefs=True)
        self.tag,self.fields=FIELDS[source];self.rows=[];self.rejected=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag!=self.tag or not all(self.fields[k] in a for k in ("number","home","away")):return
        row={k:(a.get(v) or "").strip() for k,v in self.fields.items()}
        if any(not row[k] or "\ufffd" in row[k] for k in ("id","number","home","away")) or row["home"]==row["away"]:
            self.rejected+=1;return
        self.rows.append(row)
def parse(source,raw):
    p=Parser(source)
    p.feed(raw.decode("gb18030" if source=="500" else "gb2312",errors="replace" if source=="500" else "strict"))
    unique={}
    for row in p.rows:
        if row["id"] in unique and unique[row["id"]]!=row:raise ValueError("conflicting source id")
        unique[row["id"]]=row
    if not unique:raise ValueError("no fixture candidates")
    return {"source":source,"url":SOURCES[source],"collected_at":datetime.now(timezone.utc).isoformat(),"raw_sha256":hashlib.sha256(raw).hexdigest(),"status":"QUARANTINED_CANDIDATES","lottery_verified":False,"reuse_permission":"UNVERIFIED","rejected":p.rejected,"records":list(unique.values())}
if __name__=="__main__":
    out=Path("v18_fixture_candidates");out.mkdir(exist_ok=True)
    report={}
    for source in FIELDS:
        try:
            with urlopen(Request(SOURCES[source],headers={"User-Agent":"JPi-Research-Diagnostic/1.0"}),timeout=20) as r:
                raw=r.read(2000001)
                if len(raw)>2000000:raise ValueError("oversized")
                report[source]=parse(source,raw)
        except Exception as e:report[source]={"status":"FAILED","error":type(e).__name__,"detail":str(e)[:200]}
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    if any(x["status"]=="FAILED" for x in report.values()):raise SystemExit(1)
