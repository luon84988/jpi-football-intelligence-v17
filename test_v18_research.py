import unittest
from v18_research_baseline import Result,history_asof,freeze,baseline,elo,davidson
from v18_score_engine import score_grid
from v18_goal_rates import estimate,predict

def fixture(id="1", available="2025-01-01T15:00:00Z"):
    return Result(id,"L","H","A","2025-01-01T12:00:00Z",available,2,0,"https://example.invalid/synthetic")

class ResearchTests(unittest.TestCase):
    def test_cutoff(self):
        r=fixture()
        self.assertEqual(history_asof(iter([r]),"2025-01-01T16:00:00Z"),[r])
        self.assertEqual(history_asof([r],r.available_at),[])
    def test_duplicate(self):
        with self.assertRaises(ValueError): freeze([fixture(),fixture()])
    def test_baseline(self):
        self.assertAlmostEqual(sum(baseline([fixture()],"L","2025-01-02T00:00:00Z")["probabilities"].values()),1)
    def test_elo(self):
        r=elo([fixture()],"2025-01-02T00:00:00Z")
        self.assertGreater(r["H"],r["A"])
        self.assertAlmostEqual(sum(r.values()),3000)
        self.assertAlmostEqual(sum(davidson(r["H"],r["A"]).values()),1)
    def test_score(self):
        for rho in (0,-0.1,0.1):
            g=score_grid(1.6,0.9,rho)
            self.assertAlmostEqual(sum(g["outcomes"].values()),1,places=9)
            self.assertGreaterEqual(min(g["grid"].values()),0)
        with self.assertRaises(ValueError): score_grid(2,2,1)
    def test_rates(self):
        r=fixture()
        with self.assertRaises(ValueError): estimate([r],"L","H","A",r.kickoff)
        g=predict([r],"L","H","A","2025-01-02T00:00:00Z")
        self.assertEqual(g["league_n"],1)
        self.assertGreater(g["home_rate"],0)
        self.assertAlmostEqual(sum(g["outcomes"].values()),1,places=9)

if __name__=="__main__": unittest.main()
