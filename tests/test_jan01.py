from datetime import datetime
import unittest
from scripts.domestic import reconcile


class JanuaryFixtureTest(unittest.TestCase):
    def test_bound_away_names(self):
        now = datetime.fromisoformat('2026-12-31T18:13:00+00:00')
        cases = [
            ('周五001', '西悉尼', '麦克阿瑟FC', '麦克阿瑟', '16:00', '2043826', '1450908', '1338508'),
            ('周五002', '米尔沃尔', '伍尔弗汉普顿', '伍尔弗', '20:30', '2043827', '1426354', '1333029'),
        ]
        for number, home, full, short, time, event, left_id, right_id in cases:
            with self.subTest(number=number):
                common = dict(sales_date='2027-01-01', match_num=number, home=home, available=True,
                              kickoff=f'2027-01-01T{time}:00+08:00', hhad_available=False,
                              odds=['2.10', '3.20', '3.10'])
                x = dict(common, source='500', away=full, provider_event_id=event,
                         provider_fixture_id=left_id, sales_end=common['kickoff'])
                y = dict(common, source='okooo', away=short, provider_fixture_id=right_id)
                rows, gaps = reconcile([x], [y], now)
                self.assertEqual(gaps, [])
                self.assertEqual(rows[0]['sources'][0]['away_source'], full)
                self.assertEqual(rows[0]['away'], short)
                self.assertEqual(x['away'], full)
                self.assertFalse(rows[0]['formal_eligible'])
                for key in ('provider_event_id', 'provider_fixture_id'):
                    self.assertFalse(reconcile([{**x, key: '0'}], [y], now)[0])
                for patch in (dict(provider_fixture_id='0'), dict(home='其他'), dict(available=False),
                              dict(away=short+'U21'), dict(kickoff='2027-01-01T18:00:00+08:00')):
                    self.assertFalse(reconcile([x], [{**y, **patch}], now)[0])
                self.assertFalse(reconcile([x], [y], datetime.fromisoformat(x['sales_end']))[0])
