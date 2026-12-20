from datetime import datetime
import unittest

from scripts.domestic import reconcile, observation_rows


class MacarthurIdentity(unittest.TestCase):
    def test_only_observed_pair_with_current_availability(self):
        now = datetime.fromisoformat('2026-12-20T17:59:10+00:00')
        common = dict(sales_date='2026-12-21', match_num='周一001', away='中央海岸',
                      kickoff='2026-12-21T16:00:00+08:00', available=True,)
        x = dict(common, home='麦克阿瑟FC', source='500', provider_event_id='2043595',
                 provider_fixture_id='1450869', sales_end=common['kickoff'])
        y = dict(common, home='麦克阿瑟', source='okooo', provider_fixture_id='1338499')
        matches, gaps = reconcile([x], [y], now)
        self.assertEqual(gaps, [])
        self.assertEqual(matches[0]['sources'][0]['home_source'], '麦克阿瑟FC')
        self.assertEqual(x['home'], '麦克阿瑟FC')
        rows = observation_rows({"500": [x], "okooo": [y]}, matches)
        self.assertEqual(rows["500"][0], matches[0]["sources"][0])
        self.assertEqual(rows["okooo"][0], y)
        self.assertEqual(rows["500"][0]["home_source"], x["home"])
        self.assertEqual(x["home"], "麦克阿瑟FC")
        self.assertFalse(matches[0]['formal_eligible'])
        for patch in [dict(provider_fixture_id='0'), dict(away='其他'),
                      dict(kickoff='2026-12-21T16:10:00+08:00'), dict(available=False)]:
            self.assertFalse(reconcile([x], [{**y, **patch}], now)[0])
        self.assertFalse(reconcile([x], [y], datetime.fromisoformat(x['sales_end']))[0])
