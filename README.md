# SwiftBar DeepSeek-V4.1-Flash Pricing Monitor

A lightweight macOS [SwiftBar](https://github.com/swiftbar/SwiftBar) menu bar plugin that shows whether the **DeepSeek-V4.1-Flash** API is currently in **peak (2× price)** or **off-peak (50% off)** hours.

- Calculates peak windows in **UTC** so it stays accurate everywhere.
- Auto-detects your **macOS local timezone** for transition times and the daily schedule (e.g., `TRT` / `UTC+3`, `PST`, `CET`, `EST`).
- Zero external dependencies — pure Python 3 standard library.
- Refreshes automatically every minute.

## What It Shows

**Menu Bar**
- During peak hours (red `#ff4d4f`): `🔴 Peak (1h 30m)` counting down until off-peak begins
- During off-peak hours (green `#52c41a`): `🟢 Off-Peak`

**Dropdown Menu**
```text
DeepSeek-V4.1-Flash Pricing
Status: Off-Peak (50% off)
Next Peak: Mon 04:00 UTC+3 (in 1d 10h 33m)
---
Current Rates (per 1M tokens)
Input (cache hit): $0.003
Input (cache miss): $0.15
Output: $0.60
---
Weekday Peak Hours (Mon–Fri UTC)
04:00–07:00 & 09:00–13:00 UTC+3
Weekends (UTC): All day Off-Peak
---
Refresh
```

## Pricing & Schedule

Peak windows apply **Monday–Friday (UTC)** only. Weekends are always off-peak.

| Window (UTC) | Status | Input (cache hit) | Input (cache miss) | Output |
| :--- | :--- | :---: | :---: | :---: |
| `01:00–04:00` (Mon–Fri) | Peak (2×) | `$0.006` | `$0.30` | `$1.20` |
| `06:00–10:00` (Mon–Fri) | Peak (2×) | `$0.006` | `$0.30` | `$1.20` |
| All other times & weekends | Off-Peak (50% off) | `$0.003` | `$0.15` | `$0.60` |

*Rates are per 1M tokens in USD.*

## Requirements

- macOS
- [SwiftBar](https://github.com/swiftbar/SwiftBar) (`brew install --cask swiftbar`)
- Python 3 (built-in `/usr/bin/python3` or Homebrew Python)

## Quick Install

### Option 1: Direct download

Replace `~/.swiftbar` with your configured SwiftBar plugin directory if different:

```bash
curl -fsSL https://raw.githubusercontent.com/SametSahin10/swiftbar-deepseek-pricing/main/deepseek-pricing.1m.py \
  -o ~/.swiftbar/deepseek-pricing.1m.py
chmod +x ~/.swiftbar/deepseek-pricing.1m.py
open -g "swiftbar://refreshallplugins"
```

### Option 2: Clone and symlink

```bash
git clone https://github.com/SametSahin10/swiftbar-deepseek-pricing.git
cd swiftbar-deepseek-pricing
chmod +x deepseek-pricing.1m.py
ln -sf "$PWD/deepseek-pricing.1m.py" ~/.swiftbar/deepseek-pricing.1m.py
open -g "swiftbar://refreshallplugins"
```

*(You can check your plugin directory with `defaults read com.ameba.SwiftBar PluginDirectory`.)*

## Customizing Refresh Interval

SwiftBar reads the refresh interval from the filename:

- `deepseek-pricing.30s.py` — every 30 seconds
- `deepseek-pricing.1m.py` — every 1 minute (default)
- `deepseek-pricing.5m.py` — every 5 minutes

## Running Tests

Pass `PYTHONDONTWRITEBYTECODE=1` so Python doesn't write `__pycache__/` alongside the plugin:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v
```

> **Tip:** Avoid leaving a `__pycache__/` folder inside your SwiftBar plugin directory—if a `.pyc` file inherits the executable bit and keeps `.1m.` in its name, SwiftBar will try to run it and display a `[?]` icon.

## License

[MIT](LICENSE)
