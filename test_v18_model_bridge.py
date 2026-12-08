import unittest
from datetime import datetime,timedelta,timezone
from v18_research_baseline import Result
from v18_model_bridge import assemble
class BridgeTest(unittest.TestCase):
    def test_bridge(self):
        rows=[]
        for i in range(32):
            t=datetime(2025,1,1,tzinfo=timezone.utc)+timedelta(days=i)
            rows.append(Result(str(i),"L","H" if i%2==0 else "A","A" if i%2==0 else "H",t.isoformat(),(t+timedelta(hours=3)).isoformat(),2,1,"https://example.invalid/synthetic"))
        fixture={"key":"test","league":"L","home_raw":"主","away_raw":"客","kickoff":"2025-03-02T00:00:00Z"}
        reg={("L","主","客"):("L","H","A")}
        out=assemble(fixture,rows,reg,"2025-03-01T00:00:00Z")
        self.assertAlmostEqual(sum(out["poisson"].values()),1,places=8)
        self.assertAlmostEqual(sum(out["elo"].values()),1,places=8)
        self.assertFalse(out["formal_eligible"])
        with self.assertRaises(ValueError): assemble(fixture,rows,{},"2025-03-01T00:00:00Z")
        with self.assertRaises(ValueError): assemble(fixture,rows,reg,"2025-03-02T00:00:00Z")
