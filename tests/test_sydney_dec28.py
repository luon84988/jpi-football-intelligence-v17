from datetime import datetime
import unittest

from scripts.domestic import observation_rows, reconcile


class SydneyIdentity(unittest.TestCase):
    def test_monday_away_alias_only_for_reviewed_pair(self):
        now = datetime.fromisoformat('2026-12-28T02:54:41+08:00')
        common = dict(sales_date='2026-12-28', match_num='周一001', home='悉尼FC',
                      kickoff='2026-12-28T16:00:00+08:00', available=True,
                      odds=None, hhad_available=False)
        x = dict(common, away='麦克阿瑟FC', source='500', provider_event_id='2043704',
                 provider_fixture_id='1450921', sales_end=common['kickoff'])
        y = dict(common, away='麦克阿瑟', source='okooo', provider_fixture_id='1338503')
        matches, gaps = reconcile([x], [y], now)
        self.assertEqual(gaps, [])
        self.assertEqual(matches[0]['away'], '麦克阿瑟')
        self.assertEqual(matches[0]['sources'][0]['away_source'], x['away'])
        self.assertEqual(x['away'], '麦克阿瑟FC')
        self.assertFalse(matches[0]['formal_eligible'])
        parsed = {'500': [x], 'okooo': [y]}
        self.assertEqual(observation_rows(parsed, matches)['500'], [matches[0]['sources'][0]])
        self.assertEqual(parsed['500'][0]['away'], '麦克阿瑟FC')
        with self.assertRaises(ValueError):
            observation_rows({'500': [{**x, 'away': 'other'}]}, matches)
        for patch in [dict(provider_fixture_id='0'), dict(away='其他'), dict(home='悉尼'),
                      dict(kickoff='2026-12-28T16:10:00+08:00'), dict(available=False),
                      dict(source='other')]:
            self.assertFalse(reconcile([x], [{**y, **patch}], now)[0])
        for key in ('provider_event_id', 'provider_fixture_id'):
            self.assertFalse(reconcile([{**x, key: '0'}], [y], now)[0])
        self.assertFalse(reconcile([x], [y], datetime.fromisoformat(x['sales_end']))[0])
