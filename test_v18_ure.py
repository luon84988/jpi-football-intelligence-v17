import unittest
from v18_ure import features,labels

class URETests(unittest.TestCase):
    def test_identical(self):
        p={"H":.6,"D":.25,"A":.15}
        f=features(1650,1500,p,p)
        self.assertAlmostEqual(f["js_divergence_nats"],0)
        self.assertAlmostEqual(f["elo_nonwin"],.4)
        self.assertAlmostEqual(f["elo_upset"],.15)
        self.assertEqual(labels(f,"D"),{"U2":1,"U3":0})
        self.assertEqual(labels(f,"A"),{"U2":1,"U3":1})
    def test_away(self):
        p={"H":.15,"D":.25,"A":.6}
        f=features(1500,1650,p,p)
        self.assertEqual(f["favorite"],"A")
        self.assertAlmostEqual(f["elo_upset"],.15)
        self.assertEqual(labels(f,"A"),{"U2":0,"U3":0})
    def test_no_favorite(self):
        p={"H":.4,"D":.3,"A":.3}
        self.assertEqual(labels(features(1500,1500,p,p),"D"),{"U2":None,"U3":None})
    def test_invalid(self):
        with self.assertRaises(ValueError):
            features(1650,1500,{"H":1,"D":1,"A":1},{"H":.4,"D":.3,"A":.3})
    def test_divergence(self):
        p={"H":1,"D":0,"A":0}
        q={"H":0,"D":0,"A":1}
        self.assertAlmostEqual(features(1650,1500,p,q)["js_divergence_nats"],__import__("math").log(2))
