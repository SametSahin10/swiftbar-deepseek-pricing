#!/usr/bin/env python3
# <swiftbar.title>DeepSeek-V4.1-Flash Pricing</swiftbar.title>
# <swiftbar.version>v1.0.0</swiftbar.version>
# <swiftbar.author>Samet Sahin</swiftbar.author>
# <swiftbar.author.github>SametSahin10</swiftbar.author.github>
# <swiftbar.desc>Tracks DeepSeek-V4.1-Flash API peak (2x) and off-peak (50% off) pricing hours in your local timezone.</swiftbar.desc>
# <swiftbar.dependencies>python3</swiftbar.dependencies>
"""SwiftBar plugin displaying DeepSeek-V4.1-Flash API peak vs. off-peak pricing."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone, tzinfo
import math

# Weekday (Mon-Fri) peak windows in UTC: (start_hour_inclusive, end_hour_exclusive).
PEAK_WINDOWS_UTC = ((1, 4), (6, 10))

PEAK_COLOR = "#ff4d4f"
OFF_PEAK_COLOR = "#52c41a"

PEAK_RATES_USD = (
    ("Input (cache hit)", "0.006"),
    ("Input (cache miss)", "0.30"),
    ("Output", "1.20"),
)

OFF_PEAK_RATES_USD = (
    ("Input (cache hit)", "0.003"),
    ("Input (cache miss)", "0.15"),
    ("Output", "0.60"),
)


def resolve_pricing_window(now_utc: datetime) -> tuple[bool, datetime]:
    """Return (is_peak, next_change_utc) for the given UTC timestamp."""
    base_date_utc = datetime(
        now_utc.year,
        now_utc.month,
        now_utc.day,
        tzinfo=timezone.utc,
    )

    if now_utc.weekday() < 5:
        for start_hour, end_hour in PEAK_WINDOWS_UTC:
            window_start_utc = base_date_utc + timedelta(hours=start_hour)
            window_end_utc = base_date_utc + timedelta(hours=end_hour)

            if window_start_utc <= now_utc < window_end_utc:
                return True, window_end_utc

    for day_offset in range(0, 4):
        candidate_date_utc = base_date_utc + timedelta(days=day_offset)

        if candidate_date_utc.weekday() >= 5:
            continue

        for start_hour, _end_hour in PEAK_WINDOWS_UTC:
            candidate_start_utc = candidate_date_utc + timedelta(hours=start_hour)

            if candidate_start_utc > now_utc:
                return False, candidate_start_utc

    raise RuntimeError("Unable to determine the next peak window transition.")


def format_countdown(time_remaining: timedelta) -> str:
    """Format a duration rounded up to whole minutes, omitting zero units."""
    total_minutes = max(1, math.ceil(time_remaining.total_seconds() / 60))
    days, remaining_minutes = divmod(total_minutes, 1440)
    hours, minutes = divmod(remaining_minutes, 60)

    parts: list[str] = []

    if days > 0:
        parts.append(f"{days}d")

    if hours > 0:
        parts.append(f"{hours}h")

    if minutes > 0:
        parts.append(f"{minutes}m")

    return " ".join(parts)


def format_timezone_label(local_dt: datetime) -> str:
    """Return a readable timezone abbreviation, normalizing numeric offsets."""
    raw_name = local_dt.tzname() or ""

    if raw_name and not raw_name.startswith(("+", "-")):
        return raw_name

    offset = local_dt.utcoffset()

    if offset is None:
        return "UTC"

    total_seconds = int(offset.total_seconds())
    sign = "+" if total_seconds >= 0 else "-"
    hours, remainder = divmod(abs(total_seconds), 3600)
    minutes = remainder // 60

    if minutes > 0:
        return f"UTC{sign}{hours}:{minutes:02d}"

    return f"UTC{sign}{hours}"


def format_next_change_local(
    now_local: datetime,
    next_change_local: datetime,
    timezone_label: str,
) -> str:
    """Format the upcoming rate change time in local time relative to now."""
    time_label = f"{next_change_local.strftime('%H:%M')} {timezone_label}"
    day_difference = (next_change_local.date() - now_local.date()).days

    if day_difference == 0:
        return f"Today {time_label}"

    if day_difference == 1:
        return f"Tomorrow {time_label}"

    day_name = next_change_local.strftime("%a")
    return f"{day_name} {time_label}"


def format_local_peak_schedule(now_utc: datetime, local_tz: tzinfo) -> str:
    """Convert the weekday UTC peak windows into a single local-time summary."""
    reference_date_utc = datetime(
        now_utc.year,
        now_utc.month,
        now_utc.day,
        tzinfo=timezone.utc,
    )
    timezone_label = format_timezone_label(now_utc.astimezone(local_tz))
    ranges: list[str] = []

    for start_hour, end_hour in PEAK_WINDOWS_UTC:
        start_local = (reference_date_utc + timedelta(hours=start_hour)).astimezone(local_tz)
        end_local = (reference_date_utc + timedelta(hours=end_hour)).astimezone(local_tz)
        ranges.append(f"{start_local.strftime('%H:%M')}–{end_local.strftime('%H:%M')}")

    return f"{' & '.join(ranges)} {timezone_label}"


def build_menu_lines(
    now_utc: datetime,
    display_tz: tzinfo | None = None,
) -> list[str]:
    """Build SwiftBar menu bar and dropdown lines for the given UTC timestamp."""
    local_tz = display_tz if display_tz is not None else now_utc.astimezone().tzinfo

    if local_tz is None:
        local_tz = timezone.utc

    is_peak, next_change_utc = resolve_pricing_window(now_utc)
    countdown_text = format_countdown(next_change_utc - now_utc)

    now_local = now_utc.astimezone(local_tz)
    next_change_local = next_change_utc.astimezone(local_tz)
    timezone_label = format_timezone_label(now_local)

    next_change_label = format_next_change_local(
        now_local,
        next_change_local,
        timezone_label,
    )
    local_schedule = format_local_peak_schedule(now_utc, local_tz)

    if is_peak:
        header_line = f"🔴 Peak ({countdown_text}) | color={PEAK_COLOR}"
        status_line = f"Status: Peak (2x price) | color={PEAK_COLOR}"
        transition_line = f"Off-Peak begins: {next_change_label} (in {countdown_text})"
        active_rates = PEAK_RATES_USD
    else:
        header_line = f"🟢 Off-Peak | color={OFF_PEAK_COLOR}"
        status_line = f"Status: Off-Peak (50% off) | color={OFF_PEAK_COLOR}"
        transition_line = f"Next Peak: {next_change_label} (in {countdown_text})"
        active_rates = OFF_PEAK_RATES_USD

    lines = [
        header_line,
        "---",
        "DeepSeek-V4.1-Flash Pricing",
        status_line,
        transition_line,
        "---",
        "Current Rates (per 1M tokens)",
    ]

    for label, rate_usd in active_rates:
        lines.append(f"{label}: ${rate_usd} | font=Menlo size=12")

    lines.extend([
        "---",
        "Weekday Peak Hours (Mon–Fri UTC)",
        f"{local_schedule} | font=Menlo size=12",
        "Weekends (UTC): All day Off-Peak",
        "---",
        "Refresh | refresh=true",
    ])

    return lines


def main() -> None:
    """Print SwiftBar output for the current UTC time."""
    now_utc = datetime.now(timezone.utc)

    for line in build_menu_lines(now_utc):
        print(line)


if __name__ == "__main__":
    main()
