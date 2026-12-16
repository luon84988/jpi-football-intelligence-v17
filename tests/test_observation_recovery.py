import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.monitor_production import LiveHTTPError, request_observation_refresh


class ObservationRecoveryTests(unittest.TestCase):
    def test_only_opted_in_upstream_denial_requests_refresh(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "output"
            for code, upstream, enabled, outcome, expected in [
                (503, 567, "1", "http_error", "refresh=yes\n"),
                (503, 567, "0", "http_error", ""),
                (401, 567, "1", "http_error", ""),
                (503, 503, "1", "http_error", ""),
                (503, 567, "1", "timeout", ""),
            ]:
                path.write_text("")
                with patch.dict(os.environ, GITHUB_OUTPUT=str(path),
                                JPI_ALLOW_THIRD_PARTY_OBSERVATIONS=enabled):
                    request_observation_refresh(LiveHTTPError(
                        code, "test", upstream_status=upstream, upstream_outcome=outcome))
                self.assertEqual(path.read_text(), expected)

    def test_recovery_requires_main_and_readback(self):
        source = (Path(__file__).resolve().parents[1] / ".github/workflows/production_health.yml").read_text()
        collect = source.split("      - name: Collect fresh", 1)[1].split("      - name:", 1)[0]
        self.assertIn("github.ref == 'refs/heads/main'", collect)
        self.assertIn("steps.probe.outputs.refresh == 'yes'", collect)
        self.assertNotIn("secrets.", collect)
        self.assertIn("python scripts/upload_observations.py\n          python scripts/monitor_production.py", source)
        self.assertIn("steps.collect.outcome != 'success'\n        run: exit 2", source)
        self.assertNotIn("contents: write", source)

    def test_renewal_only_after_eight_minutes(self):
        from datetime import datetime, timedelta, timezone
        from scripts import monitor_production as monitor
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "result"
            for age, observed, expected in [(60, True, ""), (600, True, "refresh=yes\n"), (600, False, "")]:
                path.write_text("")
                payload = dict(source="test", updatedAt=(datetime.now(timezone.utc)-timedelta(seconds=age)).isoformat())
                with patch.dict(os.environ, GITHUB_OUTPUT=str(path), JPI_API_URL="https://example.com"), \
                     patch.object(monitor, "read_current_feed", return_value=payload), \
                     patch.object(monitor, "observation_source", return_value=observed), \
                     patch.object(monitor, "build_dashboard_payload", return_value=dict(matches=[{}])):
                    self.assertEqual(monitor.check(), 0)
                self.assertEqual(path.read_text(), expected)
