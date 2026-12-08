"""Generate conservative cross-source team-name review candidates; never auto-merge identities."""
import json,re,sqlite3,unicodedata,hashlib
from pathlib import Path
from difflib import SequenceMatcher
def norm(s):
    s=unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower()
    s=re.sub(r"[^a-z0-9]+"," ",s)
    drop={"fc","cf","sc","afc","club","football","soccer"}
    return " ".join(x for x in s.split() if x not in drop)
def score(a,b):
    x,y=norm(a),norm(b)
    if not x or not y:return 0.0
    if x==y:return 1.0
    return max(SequenceMatcher(None,x,y).ratio(),SequenceMatcher(None," ".join(sorted(x.split()))," ".join(sorted(y.split()))).ratio())
def run(folder=Path("v18_global"),threshold=.82):
    manifest=json.loads((folder/"manifest.json").read_text());commit=manifest["source_commit"]
    with sqlite3.connect(folder/"gfid.sqlite") as db:
        rows=db.execute("SELECT country_code,raw_name FROM team_candidates ORDER BY country_code,raw_name").fetchall()
    by_country={}
    for country,name in rows:by_country.setdefault(country,[]).append(name)
    candidates=[]
    for country,names in sorted(by_country.items()):
        for i,a in enumerate(names):
            for b in names[i+1:]:
                s=score(a,b)
                if s>=threshold and norm(a)!=norm(b):
                    pair=sorted([a,b]);pid=hashlib.sha256(json.dumps([commit,country,pair],ensure_ascii=False).encode()).hexdigest()
                    candidates.append({"review_id":pid,"country_code":country,"source_names":pair,"similarity":round(s,4),"decision":"PENDING_HUMAN_OR_INDEPENDENT_EVIDENCE","merge_allowed":False})
    out={"source_commit":commit,"algorithm":"unicode-ascii-normalization+token-order-insensitive-ratio","threshold":threshold,"candidate_pairs":candidates,"pair_count":len(candidates),"auto_merges":0,"formal_eligible":False}
    (folder/"cross_source_name_review.json").write_text(json.dumps(out,ensure_ascii=False,indent=2))
    print(json.dumps({"candidate_pairs":len(candidates),"auto_merges":0,"formal_eligible":False}))
if __name__=="__main__":run()
