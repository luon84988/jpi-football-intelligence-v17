import json,sqlite3,tempfile,unittest
from pathlib import Path
from v18_gfid_team_registry import run,country_code_from_competition
class TeamRegistryScopeTests(unittest.TestCase):
    def test_three_letter_country_code_is_preserved(self):
        self.assertEqual(country_code_from_competition("sco.1"),"sco")
    def test_two_letter_country_code_is_preserved(self):
        self.assertEqual(country_code_from_competition("en.1"),"en")
    def test_ignores_stale_candidates_and_uses_current_revision(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td); commit="rev-current"
            (p/"manifest.json").write_text(json.dumps({"source_commit":commit}))
            (p/"team_profiles.json").write_text(json.dumps({"profiles":[]}))
            db=sqlite3.connect(p/"gfid.sqlite")
            db.execute("CREATE TABLE observations(source_commit TEXT,competition TEXT,home_raw TEXT,away_raw TEXT,dataset TEXT,match_date TEXT)")
            db.execute("CREATE TABLE team_candidates(team_id TEXT,country_code TEXT,raw_name TEXT)")
            db.execute("INSERT INTO team_candidates VALUES('stale','en','Old Team')")
            db.executemany("INSERT INTO observations VALUES(?,?,?,?,?,?)",[(commit,"en.1","Alpha","Beta","src-a","2026-01-01"),("old-rev","en.1","Old Team","Other","src-old","2025-01-01")])
            db.commit(); db.close()
            run(p)
            out=json.loads((p/"team_identity_registry.json").read_text())
            self.assertEqual({x["source_name"] for x in out["teams"]},{"Alpha","Beta"})
            self.assertEqual(out["candidate_team_count"],2)
            self.assertEqual(out["certified_team_count"],0)
if __name__=="__main__": unittest.main()
