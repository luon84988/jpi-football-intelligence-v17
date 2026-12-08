import unittest
from v18_gfid_name_match import norm,score
class NameMatchTests(unittest.TestCase):
 def test_normalizes_club_suffix(self): self.assertEqual(norm("Arsenal FC"),norm("Arsenal"))
 def test_token_order(self): self.assertGreaterEqual(score("United Manchester","Manchester United"),.82)
 def test_different_names_not_exact(self): self.assertLess(score("Arsenal","Chelsea"),.82)
if __name__=="__main__": unittest.main()
