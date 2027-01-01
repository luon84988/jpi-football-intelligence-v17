import unittest
from unittest.mock import patch
from scripts.form_evidence import resolved_pairs


class WesternSydneyDirectory(unittest.TestCase):
    def test_require_unique_australian_pair(self):
        match = {'home': '西悉尼', 'away': '麦克阿瑟'}
        for slug, labels, expected in [
            ('aus.1', ['Western Sydney Wanderers', 'Macarthur FC'], [(match, 1, 2)]),
            ('aus.1', ['Western Sydney Wanderers FC', 'Macarthur FC'], [(match, 1, 2)]),
            ('aus.1', ['Western Sydney Wanderers U21', 'Macarthur FC'], []),
            ('aus.1', ['Western Sydney Wanderers', 'Macarthur FC', 'Macarthur FC'], []),
            ('eng.1', ['Western Sydney Wanderers', 'Macarthur FC'], []),
        ]:
            with self.subTest(slug=slug, labels=labels):
                teams = [{'team': {'displayName': name, 'id': str(i)}}
                         for i, name in enumerate(labels, 1)]
                data = {'sports': [{'leagues': [{'slug': slug, 'teams': teams}]}]}
                with patch('scripts.form_evidence.fetch', return_value=(data, 'test')):
                    self.assertEqual(list(resolved_pairs([match])), expected)
