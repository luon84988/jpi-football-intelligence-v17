import unittest
from v18_gfid_identity import fixture_key
class FixtureIdentityTests(unittest.TestCase):
    def test_different_dates_are_distinct_fixtures(self):
        self.assertNotEqual(fixture_key("en.1","2025-26","2025-08-10","A","B"),fixture_key("en.1","2025-26","2026-02-10","A","B"))
    def test_same_event_same_key(self):
        self.assertEqual(fixture_key("en.1","2025-26","2025-08-10","A","B"),fixture_key("en.1","2025-26","2025-08-10","A","B"))
    def test_home_away_order_preserved(self):
        self.assertNotEqual(fixture_key("en.1","2025-26","2025-08-10","A","B"),fixture_key("en.1","2025-26","2025-08-10","B","A"))
if __name__=="__main__":unittest.main()
