"""Fetch and freeze historical inputs; run exploratory per-league evaluation."""
import json
from pathlib import Path
from urllib.request import urlopen
from v18_openfootball import parse
from v18_walk_forward import evaluate

def main():
    out=Path("v18_artifacts")
    out.mkdir(exist_ok=True)
    manifest=[]
    reports={}
    for league in ("en","es","de","it","fr"):
        rows=[]
        for season in ("2022-23","2023-24","2024-25","2025-26"):
            url=f"https://raw.githubusercontent.com/openfootball/football.json/master/{season}/{league}.1.json"
            with urlopen(url,timeout=30) as response:
                raw=response.read(5_000_001)
            if len(raw)>5_000_000: raise ValueError("oversized input")
            parsed,meta=parse(raw,league,url)
            (out/f"{season}-{league}-{meta['raw_sha256']}.json").write_bytes(raw)
            manifest.append({"source":url,**meta})
            rows.extend(parsed)
        reports[league]=evaluate(rows,"2025-01-01T00:00:00Z","2026-01-01T00:00:00Z")
    (out/"report.json").write_text(json.dumps({"status":"EXPLORATORY_ONLY","strict_pit":False,"manifest":manifest,"reports":reports},indent=2),encoding="utf-8")

if __name__=="__main__": main()
