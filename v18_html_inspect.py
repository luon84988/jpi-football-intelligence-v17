"""Inspect actual public HTML structure before defining source-specific selectors."""
import json,re,hashlib
from html.parser import HTMLParser
from collections import Counter
from urllib.request import Request,urlopen
from pathlib import Path
from v18_source_probe import SOURCES

class Structure(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags=Counter(); self.classes=Counter(); self.attrs=Counter(); self.rows=[]; self.row=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs); self.tags[tag]+=1
        self.classes.update(tag+":"+x for x in (a.get("class") or "").split())
        self.attrs.update(tag+":"+k for k in a)
        if tag=="tr": self.row=[]
    def handle_data(self,data):
        if self.row is not None and data.strip(): self.row.append(data.strip())
    def handle_endtag(self,tag):
        if tag=="tr" and self.row is not None:
            if len(self.rows)<30: self.rows.append(" ".join(self.row)[:400])
            self.row=None

def inspect(raw,charset):
    declared=charset
    meta=re.findall(rb'charset\s*=\s*["\']?([a-zA-Z0-9_-]+)',raw[:8192],re.I)
    candidates=list(dict.fromkeys([x.decode("ascii") for x in meta]+[charset,"utf-8-sig","gb18030","gbk"]))
    errors=[]
    for encoding in candidates:
        try:
            html=raw.decode(encoding,errors="strict")
            charset=encoding
            break
        except (UnicodeError,LookupError) as e:
            errors.append({"encoding":encoding,"error":str(e)[:160]})
    else:
        charset="gb18030"
        html=raw.decode(charset,errors="replace")
    replacements=html.count("\ufffd")
    p=Structure();p.feed(html)
    return {"sha256":hashlib.sha256(raw).hexdigest(),"charset":charset,"declared_charset":declared,"decode_errors":errors,"replacement_count":replacements,"decode_quality":"LOSSY_DIAGNOSTIC_ONLY" if replacements else "STRICT","tags":p.tags.most_common(30),"classes":p.classes.most_common(60),"attributes":p.attrs.most_common(60),"row_examples":p.rows,"match_number_mentions":len(re.findall(r"周[一二三四五六日天]\\s*\\d{3}",html)),"status":"STRUCTURE_ONLY"}
if __name__=="__main__":
    out=Path("v18_parser_diagnostics");out.mkdir(exist_ok=True)
    reports={}
    for name in ("500","okooo"):
        try:
            with urlopen(Request(SOURCES[name],headers={"User-Agent":"JPi-Research-Diagnostic/1.0"}),timeout=20) as r:
                raw=r.read(2000001)
                if len(raw)>2000000: raise ValueError("oversized response")
                charset=r.headers.get_content_charset() or ("gb18030" if name=="500" else "utf-8")
                reports[name]=inspect(raw,charset)
        except Exception as e: reports[name]={"status":"FAILED","error":type(e).__name__,"detail":str(e)[:200]}
    (out/"structure.json").write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding="utf-8")
    if any(r["status"]=="FAILED" for r in reports.values()): raise SystemExit(1)
