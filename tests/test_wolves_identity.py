from datetime import datetime
import unittest

from scripts.domestic import reconcile, observation_rows


class WolvesIdentity(unittest.TestCase):
    def test_scoped_pair_preserves_names_and_rejects_other_fixtures(self):
        now = datetime.fromisoformat('2026-12-26T13:57:34+08:00')
        common = dict(sales_date='2026-12-26', match_num='周六011', away='斯旺西',
                      kickoff='2026-12-26T23:00:00+08:00', available=True)
        x = dict(common, home='伍尔弗汉普顿', source='500', provider_event_id='2043691',
                 provider_fixture_id='1426293', sales_end=common['kickoff'])
        y = dict(common, home='伍尔弗', source='okooo', provider_fixture_id='1333011')
        matches, gaps = reconcile([x], [y], now)
        self.assertEqual(gaps, [])
        self.assertEqual(matches[0]['home'], '伍尔弗')
        self.assertEqual(matches[0]['sources'][0]['home_source'], '伍尔弗汉普顿')
        self.assertEqual(x['home'], '伍尔弗汉普顿')
        rows = observation_rows({"500": [x], "okooo": [y]}, matches)
        self.assertEqual(rows["500"][0], matches[0]["sources"][0])
        self.assertEqual(rows["okooo"][0], y)
        self.assertFalse(matches[0]['formal_eligible'])
        for patch in [dict(provider_fixture_id='0'), dict(away='其他'), dict(home='狼队'),
                      dict(kickoff='2026-12-26T23:10:00+08:00'), dict(available=False)]:
            self.assertFalse(reconcile([x], [{**y, **patch}], now)[0])
        for key in ('provider_event_id', 'provider_fixture_id'):
            self.assertFalse(reconcile([{**x, key: '0'}], [y], now)[0])
        self.assertFalse(reconcile([x], [y], datetime.fromisoformat(x['sales_end']))[0])
