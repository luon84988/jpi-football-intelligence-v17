import unittest
from unittest.mock import patch
from scripts.form_evidence import resolved_pairs


class DirectoryTests(unittest.TestCase):
    def test_only_unambiguous_directory(self):
        for slug, extra, expected in [('ger.1', [], 1), ('ita.1', [], 0),
                                      ('ger.1', [{'team': {'displayName': 'Bayern Munich', 'id': '3'}}], 0)]:
            teams = [{'team': {'displayName': label, 'id': str(i+1)}} for i,label in enumerate(['Bayern Munich','Werder Bremen'])]
            data = {'sports':[{'leagues':[{'slug':slug,'teams':teams+extra}]}]}
            with patch('scripts.form_evidence.fetch', return_value=(data,'test')):
                self.assertEqual(len(list(resolved_pairs([{'home':'拜仁','away':'不来梅'}]))), expected)

    def test_unavailable_and_existing(self):
        with patch('scripts.form_evidence.fetch', side_effect=TimeoutError):
            pairs = list(resolved_pairs([{'home':'拜仁','away':'不来梅'}, {'home':'利物浦','away':'曼联'}]))
            self.assertEqual([p[1:] for p in pairs], [(364,360)])

    def test_matchday_pairs_require_exact_unique_provider_teams(self):
        fixtures = [
            ('jpn.1', '川崎前锋', '柏太阳神', 'Kawasaki Frontale', 'Kashiwa Reysol'),
            ('aus.1', '中央海岸', '墨尔本城', 'Central Coast Mariners FC', 'Melbourne City FC'),
            ('aus.1', '中央海岸', '墨尔本城', 'Central Coast Mariners', 'Melbourne City FC'),
            ('aus.1', '墨胜利', '惠灵顿', 'Melbourne Victory', 'Wellington Phoenix'),
            ('aus.1', '墨尔本城', '墨胜利', 'Melbourne City FC', 'Melbourne Victory'),
            ('eng.1', '曼联', '桑德兰', 'Manchester United', 'Sunderland'),
            ('eng.1', '水晶宫', '伯恩茅斯', 'Crystal Palace', 'AFC Bournemouth'),
            ('eng.1', '富勒姆', '阿森纳', 'Fulham', 'Arsenal'),
            ('eng.1', '布伦特', '纽卡斯尔', 'Brentford', 'Newcastle United'),
            ('esp.1', '奥萨苏纳', '比利亚雷', 'Osasuna', 'Villarreal'),
            ('ita.1', 'AC米兰', '科莫', 'AC Milan', 'Como'),
            ('ger.1', '美因茨', '科隆', 'Mainz', 'FC Cologne'),
            ('ned.1', 'SBV精英', '阿尔克马', 'Excelsior', 'AZ Alkmaar'),
        ]
        for slug, home, away, h, a in fixtures:
            with self.subTest(slug=slug):
                match = {'home': home, 'away': away}
                teams = [{'team': {'id': str(i), 'displayName': label}}
                         for i, label in enumerate([h, a], 1)]
                data = {'sports': [{'leagues': [{'slug': slug, 'teams': teams}]}]}
                with patch('scripts.form_evidence.fetch', return_value=(data, 'test')) as get:
                    self.assertEqual(list(resolved_pairs([match])), [(match, 1, 2)])
                    get.assert_called_once_with(slug + '/teams?limit=100')
                    teams[1]['team']['displayName'] += ' U21'
                    self.assertEqual(list(resolved_pairs([match])), [])
