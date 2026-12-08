"""Append-only provenance ledger. Source licensing and identity remain unverified until independently reviewed."""
import hashlib,json,sqlite3
from pathlib import Path
from datetime import datetime,timezone
def run(folder=Path("v18_global")):
    manifest_path=folder/"manifest.json";manifest=json.loads(manifest_path.read_text());commit=manifest["source_commit"]
    with sqlite3.connect(folder/"gfid.sqlite") as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS provenance_events(
          event_id TEXT PRIMARY KEY, source_commit TEXT NOT NULL, dataset TEXT NOT NULL,
          row_index INTEGER, source_url TEXT NOT NULL, raw_sha256 TEXT NOT NULL,
          observed_at TEXT NOT NULL, source_license_status TEXT NOT NULL,
          identity_status TEXT NOT NULL, event_type TEXT NOT NULL);
        CREATE TRIGGER IF NOT EXISTS provenance_no_update BEFORE UPDATE ON provenance_events
        BEGIN SELECT RAISE(ABORT,'append-only provenance ledger'); END;
        CREATE TRIGGER IF NOT EXISTS provenance_no_delete BEFORE DELETE ON provenance_events
        BEGIN SELECT RAISE(ABORT,'append-only provenance ledger'); END;
        """)
        for ds in manifest["datasets"]:
            if ds["status"]!="RESEARCH_RAW":continue
            path=folder/ds["path"].replace("/","__")
            if not path.exists():raise ValueError("missing raw dataset")
            rawhash=hashlib.sha256(path.read_bytes()).hexdigest()
            if rawhash!=ds["sha256"]:raise ValueError("raw evidence hash mismatch")
            rows=db.execute("SELECT row_index FROM observations WHERE source_commit=? AND dataset=? ORDER BY row_index",(commit,ds["path"])).fetchall()
            for (idx,) in rows:
                body=[commit,ds["path"],idx,ds["url"],rawhash,manifest["collected_at"]]
                eid=hashlib.sha256(json.dumps(body,separators=(",",":")).encode()).hexdigest()
                db.execute("INSERT OR IGNORE INTO provenance_events VALUES (?,?,?,?,?,?,?,?,?,?)",(eid,commit,ds["path"],idx,ds["url"],rawhash,manifest["collected_at"],"PENDING_INDEPENDENT_LICENSE_REVIEW","UNVERIFIED","RAW_OBSERVATION"))
        total=db.execute("SELECT count(*) FROM provenance_events WHERE source_commit=?",(commit,)).fetchone()[0]
        bad=db.execute("PRAGMA integrity_check").fetchone()[0]
        if bad!="ok":raise ValueError(bad)
    report={"source_commit":commit,"manifest_sha256":hashlib.sha256(manifest_path.read_bytes()).hexdigest(),"provenance_events":total,"append_only":True,"source_license_review":"PENDING","formal_eligible":False,"generated_at":datetime.now(timezone.utc).isoformat()}
    (folder/"provenance_report.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
if __name__=="__main__":run()
