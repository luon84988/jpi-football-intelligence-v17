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
