"""Unit tests for deepseek-pricing.1m.py."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import importlib.util
from pathlib import Path
import unittest

PLUGIN_PATH = Path(__file__).with_name("deepseek-pricing.1m.py")
TRT_TZ = timezone(timedelta(hours=3), name="TRT")
PST_TZ = timezone(timedelta(hours=-8), name="PST")


def load_plugin_module():
    """Load the SwiftBar plugin script despite dots in its filename."""
    spec = importlib.util.spec_from_file_location("deepseek_pricing", PLUGIN_PATH)

    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load module from {PLUGIN_PATH}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


plugin = load_plugin_module()


class DeepSeekPricingTests(unittest.TestCase):
    """Verify peak/off-peak transitions, countdowns, rates, and timezones."""

    def test_peak_window_one_in_trt(self) -> None:
        now_utc = datetime(2026, 12, 21, 2, 30, tzinfo=timezone.utc)
        lines = plugin.build_menu_lines(now_utc, display_tz=TRT_TZ)

        self.assertEqual(lines[0], "🔴 Peak (1h 30m) | color=#ff4d4f")
        self.assertIn("Status: Peak (2x price) | color=#ff4d4f", lines)
        self.assertIn("Off-Peak begins: Today 07:00 TRT (in 1h 30m)", lines)
        self.assertIn("Input (cache hit): $0.006 | font=Menlo size=12", lines)
        self.assertIn("Input (cache miss): $0.30 | font=Menlo size=12", lines)
        self.assertIn("Output: $1.20 | font=Menlo size=12", lines)
        self.assertIn("04:00–07:00 & 09:00–13:00 TRT | font=Menlo size=12", lines)

    def test_peak_window_two_in_trt(self) -> None:
        now_utc = datetime(2026, 12, 23, 8, 15, tzinfo=timezone.utc)
        lines = plugin.build_menu_lines(now_utc, display_tz=TRT_TZ)

        self.assertEqual(lines[0], "🔴 Peak (1h 45m) | color=#ff4d4f")
        self.assertIn("Off-Peak begins: Today 13:00 TRT (in 1h 45m)", lines)
        self.assertIn("Output: $1.20 | font=Menlo size=12", lines)

    def test_between_peak_windows_in_trt(self) -> None:
        now_utc = datetime(2026, 12, 22, 5, 0, tzinfo=timezone.utc)
        lines = plugin.build_menu_lines(now_utc, display_tz=TRT_TZ)

        self.assertEqual(lines[0], "🟢 Off-Peak | color=#52c41a")
        self.assertIn("Status: Off-Peak (50% off) | color=#52c41a", lines)
        self.assertIn("Next Peak: Today 09:00 TRT (in 1h)", lines)
        self.assertIn("Input (cache hit): $0.003 | font=Menlo size=12", lines)
        self.assertIn("Input (cache miss): $0.15 | font=Menlo size=12", lines)
        self.assertIn("Output: $0.60 | font=Menlo size=12", lines)

    def test_exact_end_boundary_is_off_peak(self) -> None:
        now_utc = datetime(2026, 12, 22, 4, 0, tzinfo=timezone.utc)
        lines = plugin.build_menu_lines(now_utc, display_tz=TRT_TZ)

        self.assertEqual(lines[0], "🟢 Off-Peak | color=#52c41a")
        self.assertIn("Next Peak: Today 09:00 TRT (in 2h)", lines)

    def test_friday_after_peak_points_to_monday(self) -> None:
        now_utc = datetime(2026, 12, 25, 15, 0, tzinfo=timezone.utc)
        lines = plugin.build_menu_lines(now_utc, display_tz=TRT_TZ)

        self.assertEqual(lines[0], "🟢 Off-Peak | color=#52c41a")
        self.assertIn("Next Peak: Mon 04:00 TRT (in 2d 10h)", lines)

    def test_weekend_during_weekday_peak_hour_is_off_peak(self) -> None:
        now_utc = datetime(2026, 12, 26, 2, 0, tzinfo=timezone.utc)
        lines = plugin.build_menu_lines(now_utc, display_tz=TRT_TZ)

        self.assertEqual(lines[0], "🟢 Off-Peak | color=#52c41a")
        self.assertIn("Next Peak: Mon 04:00 TRT (in 1d 23h)", lines)

    def test_non_trt_timezone_pst(self) -> None:
        now_utc = datetime(2026, 12, 21, 2, 30, tzinfo=timezone.utc)
        lines = plugin.build_menu_lines(now_utc, display_tz=PST_TZ)

        self.assertEqual(lines[0], "🔴 Peak (1h 30m) | color=#ff4d4f")
        self.assertIn("Off-Peak begins: Today 20:00 PST (in 1h 30m)", lines)
        self.assertIn("17:00–20:00 & 22:00–02:00 PST | font=Menlo size=12", lines)

    def test_numeric_offset_timezone_labels(self) -> None:
        dt_plus_3 = datetime(
            2026,
            12,
            26,
            12,
            0,
            tzinfo=timezone(timedelta(hours=3), name="+03"),
        )
        dt_plus_5_30 = datetime(
            2026,
            12,
            26,
            12,
            0,
            tzinfo=timezone(timedelta(hours=5, minutes=30), name="+0530"),
        )

        self.assertEqual(plugin.format_timezone_label(dt_plus_3), "UTC+3")
        self.assertEqual(plugin.format_timezone_label(dt_plus_5_30), "UTC+5:30")


if __name__ == "__main__":
    unittest.main()
