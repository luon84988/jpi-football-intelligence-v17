import unittest
from v18_research_baseline import Result
from v18_venue_strength import fit,predict_venue

class VenueTests(unittest.TestCase):
    def test_positive_and_cutoff(self):
        rows=[Result("1","L","H","A","2025-01-01T12:00:00Z","2025-01-01T15:00:00Z",2,0,"https://example.invalid/synthetic")]
        cutoff="2025-01-03T00:00:00Z"
        m=fit(rows,"L",cutoff)
        future=Result("2","L","H","A","2025-01-04T12:00:00Z","2025-01-04T15:00:00Z",0,9,"https://example.invalid/synthetic")
        self.assertEqual(m,fit(rows+[future],"L",cutoff))
        self.assertTrue(all(v>0 for t in m["teams"].values() for v in t.values()))
        self.assertAlmostEqual(sum(predict_venue(m,"H","A")["outcomes"].values()),1,places=8)
    def test_empty(self):
        with self.assertRaises(ValueError):
            fit([],"L","2025-01-03T00:00:00Z")
