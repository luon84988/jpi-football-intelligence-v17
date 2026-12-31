import copy
import io
import json
from pathlib import Path
from contextlib import redirect_stdout
from tempfile import TemporaryDirectory
from unittest.mock import patch
from scripts import domestic
import re
from datetime import datetime, timezone
import unittest

from scripts.domestic import parse_500, parse_okooo, reconcile, decode_html, render_report

NOW = datetime(2026, 10, 29, 7, 0, tzinfo=timezone.utc)
FIVE = '''<table><tr class="bet-tb-tr" data-processdate="2026-10-29" data-matchnum="周四001"
data-homesxname="甲队" data-awaysxname="乙队" data-matchdate="2026-10-30" data-matchtime="01:00"
data-buyendtime="2026-10-29 22:00:00" data-isend="0" data-isactive="1" data-subactive="nspfgg:1"
data-id="123"><td><p data-type="nspf" data-value="3" data-sp="2.10"></p>
<p data-type="nspf" data-value="1" data-sp="3.20"></p><p data-type="nspf" data-value="0" data-sp="3.10"></p>
<p data-type="spf" data-value="3" data-sp="9.00"></p></td></tr></table>'''
OK = '''<div class="cont"><div id="ChangeDate"><a>2026-10-29 星期四</a><ul><li>2026-10-28</li></ul></div>
<div class="touzhu_1" data-ordercn="周四001" data-end="0" data-mid="456">
<div class="shijian" title="比赛时间:2026-10-30 01:00:00">22:00</div>
<div data-wf="0" data-wz="0" data-sp="2.10"><div class="zhum" title="甲队"></div></div>
<div data-wf="0" data-wz="1" data-sp="3.20"></div>
<div data-wf="0" data-wz="2" data-sp="3.10"><div class="zhum" title="乙队"></div></div>
<div data-wf="1" data-wz="0" data-sp="9.00"></div></div></div>'''


class DomesticTests(unittest.TestCase):
    def test_explicit_zero_with_previous_day_stays_blocked(self):
        page = '<div class="filter-evtnums">总 <span>0</span> 场比赛</div>'
        with TemporaryDirectory() as tmp, patch.object(domestic, "ROOT", Path(tmp)), \
                patch.object(domestic, "datetime", wraps=datetime) as clock, \
                patch.object(domestic, "fetch_page", side_effect=[(page, "a", 0), (OK, "b", 0)]), \
                redirect_stdout(io.StringIO()) as output:
            clock.now.return_value = datetime(2026, 10, 29, 16, 1, tzinfo=timezone.utc)
            self.assertEqual(domestic.main(), 2)
            reports = Path(tmp) / "reports"
            data = json.loads((reports / "domestic-latest.json").read_text(encoding="utf-8"))
            self.assertEqual([s["status"] for s in data["sources"]], ["success", "success"])
            self.assertEqual(data["sources"][0]["empty_page_reason"], "explicit_zero_fixture_count")
            self.assertEqual(data["matches"], [])
            self.assertFalse(data["formal_eligible"])
            self.assertEqual(data["gaps"], [{"reason": "no_current_sales_date_rows",
                "sales_date": "2026-10-30", "observed_sales_dates": {"500": [], "okooo": ["2026-10-29"]}}])
            summary = json.loads(output.getvalue())
            self.assertEqual(summary["sales_date"], "2026-10-30")
            self.assertEqual(summary["observed_sales_dates"], data["gaps"][0]["observed_sales_dates"])
            self.assertIn("no_current_sales_date_rows", summary["gap_reasons"])
            self.assertIn("no_current_sales_date_rows", (reports / "domestic-latest.md").read_text(encoding="utf-8"))

    def test_unrecognized_or_conflicting_counts_still_fail(self):
        zero = '<div class="filter-evtnums">总0场比赛</div>'
        for page in ("", "总0场比赛", zero * 2, zero.replace("0", "10"), zero.replace("0", "0场比赛 总1")):
            with self.assertRaises(ValueError):
                domestic.parse_500_source(page)

    def setUp(self):
        self.left, self.right = parse_500(FIVE), parse_okooo(OK)

    def test_parsers_and_reconcile_accept_pages_without_prices(self):
        left = parse_500(re.sub(r' data-sp="[^"]*"', '', FIVE))
        right = parse_okooo(re.sub(r' data-sp="[^"]*"', '', OK))
        rows, gaps = reconcile(left, right, NOW)
        self.assertEqual(gaps, [])
        self.assertEqual(len(rows), 1)
        self.assertFalse(rows[0]["formal_eligible"])
        self.assertNotIn("reported_sp", rows[0])
        self.assertNotIn("hhad", rows[0])

    def test_readable_report_escapes_external_team_names(self):
        row = reconcile(self.left, self.right, NOW)[0][0]
        row["home"] = '<script>alert(1)</script>|甲队'
        report = render_report({"sales_date": "2026-10-29", "observed_at": NOW.isoformat(), "matches": [row], "sources": [], "gaps": []})
        self.assertNotIn('<script>', report)
        self.assertIn('&lt;script&gt;', report)
        self.assertIn('官方未核验', report)

    def test_legacy_charset_superset_handles_extended_chinese(self):
        text, replacements = decode_html("甲𠮷乙".encode("gb18030"), "gb2312")
        self.assertEqual(text, "甲𠮷乙")
        self.assertEqual(replacements, 0)
        text, replacements = decode_html(b"<aside>\x80</aside>" + FIVE.encode("gb18030"), "gbk")
        self.assertEqual(replacements, 1)
        self.assertEqual(len(parse_500(text)), 1)

    def test_undecodable_team_never_becomes_a_confirmed_match(self):
        for row in self.left + self.right:
            row["home"] = "甲\ufffd队"
        rows, gaps = reconcile(self.left, self.right, NOW)
        self.assertEqual(rows, [])
        self.assertEqual(gaps[0]["reason"], "undecodable_fixture_identity")

    def test_reads_correct_market_and_overnight_sales_date(self):
        rows, gaps = reconcile(self.left, self.right, NOW)
        self.assertEqual(len(rows), 1)
        self.assertEqual(gaps, [])
        self.assertEqual(rows[0]["sales_date"], "2026-10-29")
        self.assertTrue(rows[0]["kickoff"].startswith("2026-10-30"))
        self.assertFalse(rows[0]["formal_eligible"])
        self.assertEqual(rows[0]["official_verification"], "NOT_VERIFIED")

    def test_missing_source_is_a_gap(self):
        rows, gaps = reconcile(self.left, [], NOW)
        self.assertEqual(rows, [])
        self.assertEqual(gaps[0]["reason"], "missing_second_source")

    def test_same_number_cannot_hide_a_different_fixture(self):
        self.right[0]["away"] = "丙队"
        rows, gaps = reconcile(self.left, self.right, NOW)
        self.assertEqual(rows, [])
        self.assertEqual(gaps[0]["reason"], "fixture_identity_conflict")

    def test_closed_or_not_selling_market_is_rejected(self):
        for side in (self.left, self.right):
            changed = copy.deepcopy(side)
            changed[0]["available"] = False
            rows, gaps = reconcile(changed if side is self.left else self.left,
                                   changed if side is self.right else self.right, NOW)
            self.assertEqual(rows, [])
            self.assertEqual(gaps[0]["reason"], "not_reported_available_by_both")

    def test_yesterday_is_not_backfilled_as_today(self):
        for row in self.left + self.right:
            row["sales_date"] = "2026-10-28"
        self.assertEqual(reconcile(self.left, self.right, NOW), ([], []))

    def test_sales_cutoff_or_kickoff_blocks_late_observations(self):
        for field in ("sales_end", "kickoff"):
            left, right = copy.deepcopy(self.left), copy.deepcopy(self.right)
            left[0][field] = "2026-10-29T14:59:00+08:00"
            if field == "kickoff":
                right[0][field] = left[0][field]
            rows, gaps = reconcile(left, right, NOW)
            self.assertEqual(rows, [])
            self.assertEqual(gaps[0]["reason"], "kickoff_or_sales_deadline_passed")

    def test_unavailable_after_close_preserves_deadline_evidence(self):
        page = FIVE.replace('data-isend="0"', 'data-isend="1"')
        with TemporaryDirectory() as tmp, patch.object(domestic, "ROOT", Path(tmp)), \
                patch.object(domestic, "datetime", wraps=datetime) as clock, \
                patch.object(domestic, "fetch_page", side_effect=[(page, "a", 0), (OK, "b", 0)]), \
                redirect_stdout(io.StringIO()) as output:
            clock.now.return_value = datetime(2026, 10, 29, 14, 0, tzinfo=timezone.utc)
            self.assertEqual(domestic.main(), 2)
            summary = json.loads(output.getvalue())
            self.assertEqual(summary["matched"], 0)
            self.assertEqual(summary["gap_reasons"], ["not_reported_available_by_both"])
            self.assertEqual(summary["closed_match_nums"], ["周四001"])
            saved = json.loads((Path(tmp) / "reports/domestic-latest.json").read_text())
            self.assertFalse(saved["formal_eligible"])
            self.assertTrue(saved["gaps"][0]["deadline_passed"])

    def test_unavailable_does_not_prove_closure(self):
        self.left[0]["available"] = False
        self.assertFalse(reconcile(self.left, self.right, NOW)[1][0].get("deadline_passed"))
        self.left[0]["sales_end"] = NOW.isoformat()
        self.right[0]["away"] = "其他队"
        self.assertNotIn("deadline_passed", reconcile(self.left, self.right, NOW)[1][0])

    def test_duplicate_identity_is_not_first_row_wins(self):
        with self.assertRaises(ValueError):
            reconcile(self.left * 2, self.right, NOW)

    def test_wrong_weekday_is_rejected(self):
        for row in self.left + self.right:
            row["match_num"] = "周三001"
        self.assertEqual(reconcile(self.left, self.right, NOW)[1][0]["reason"], "invalid_jingcai_number")


if __name__ == "__main__":
    unittest.main()

