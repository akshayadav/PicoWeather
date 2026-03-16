# PicoWeather — Project Plan

## Overview

A standalone weather station using Raspberry Pi Pico W and Waveshare 1.8" LCD (ST7735S, 160×128, SPI).
Displays rotating time and weather for 5 cities, powered by free public APIs over Wi-Fi.

## Hardware

- **Board:** Raspberry Pi Pico W (RP2040 + CYW43439 Wi-Fi)
- **Display:** Waveshare 1.8" LCD for Pico (160×128, 65K RGB, ST7735S, SPI)
- **Power:** Any 5V micro-USB adapter

### Pin Connections (Waveshare default — plugs directly onto Pico header)

| LCD Pin | Pico GPIO | Function      |
|---------|-----------|---------------|
| VCC     | 3V3       | Power         |
| GND     | GND       | Ground        |
| DIN     | GP11      | SPI1 MOSI     |
| CLK     | GP10      | SPI1 SCK      |
| CS      | GP9       | Chip Select   |
| DC      | GP8       | Data/Command  |
| RST     | GP12      | Reset         |
| BL      | GP13      | Backlight     |

## Software Stack

- **Language:** MicroPython
- **Firmware:** Official MicroPython for Pico W (`rp2-pico-w` .uf2)
- **Display driver:** Custom ST7735 driver using `framebuf`
- **Networking:** Built-in `network`, `urequests`, `ntptime`

## Cities

| City             | Latitude | Longitude | Timezone             | UTC Offset      | DST  |
|------------------|----------|-----------|----------------------|-----------------|------|
| Indore, MP       | 22.72    | 75.86     | Asia/Kolkata         | +5:30           | No   |
| Idaho Falls, ID  | 43.49    | -112.03   | America/Boise        | -7:00 (MST)     | Yes  |
| Santa Clara, CA  | 37.35    | -121.95   | America/Los_Angeles  | -8:00 (PST)     | Yes  |
| Ahmedabad, GJ    | 23.02    | 72.57     | Asia/Kolkata         | +5:30           | No   |
| Palo Alto, CA    | 37.44    | -122.14   | America/Los_Angeles  | -8:00 (PST)     | Yes  |

## Data Sources

### Weather — Open-Meteo API
- **URL:** `https://api.open-meteo.com/v1/forecast?latitude={}&longitude={}&current_weather=true`
- **Cost:** Free for non-commercial use
- **API key:** None required
- **Rate limit:** 10,000 calls/day (we use ~480/day)

### Time — NTP via `ntptime`
- Uses `pool.ntp.org` (built into MicroPython)
- Syncs Pico's RTC to UTC
- Timezone offsets applied in code
- US DST calculated: 2nd Sunday March → 1st Sunday November

## Architecture

```
┌─────────────────────────────────────┐
│           Main Loop                 │
│  ┌───────────────────────────────┐  │
│  │  1. Ensure Wi-Fi connected    │  │
│  │     └─ retry with backoff     │  │
│  │  2. Sync NTP time (periodic)  │  │
│  │     └─ retry, use cached time │  │
│  │  3. Fetch weather (periodic)  │  │
│  │     └─ retry, use cached data │  │
│  │  4. Update display            │  │
│  │  5. Sleep until next cycle    │  │
│  └───────────────────────────────┘  │
└─────────────────────────────────────┘
```

## Connection Resilience

- **Wi-Fi auto-reconnect:** Checked before every API call; reconnects with radio reset on failure
- **API retry:** Exponential backoff (1s, 2s, 4s), up to 3 retries
- **Graceful degradation:** Cached weather shown when offline; RTC keeps ticking if NTP fails
- **Offline indicator:** Display shows red "WiFi" when disconnected
- **Watchdog timer:** `machine.WDT(timeout=30000)` auto-reboots Pico if code hangs for 30s

No personal server is needed. The Pico W is a direct HTTP client to free public APIs. If an API is temporarily down, cached data is displayed. When it recovers, fresh data is fetched automatically.

## Display Layout (Rotating Single City View)

```
┌──────────────────────────────┐
│ PicoWeather           WiFi ● │  <- header + WiFi status
│                              │
│  Indore, India               │  <- city name
│  09:15:32    Wed, Mar 11     │  <- local time + date
│  ──────────────────────────  │
│  [☀]  32C                    │  <- icon + temperature
│       Clear                  │  <- condition
│       Wind: 12 km/h          │  <- wind speed
│  Just now                    │  <- data freshness
│                              │
│  ● ● ○ ○ ○          2/5     │  <- page indicator
└──────────────────────────────┘
```

Auto-rotates every 5 seconds through all 5 cities.

## Update Intervals

| Data            | Interval   | Reason                              |
|-----------------|------------|-------------------------------------|
| NTP time sync   | 6 hours    | RTC drifts ~2s/hour                 |
| Weather fetch   | 15 minutes | Weather doesn't change fast         |
| Display refresh | 1 second   | Updates clock seconds in real-time  |
| City rotation   | 5 seconds  | Comfortable reading pace            |

## File Structure

```
PicoWeather/
├── PLAN.md            # This file
├── config.py          # Wi-Fi credentials, city list, settings
├── main.py            # Entry point — runs on boot
├── wifi.py            # Wi-Fi connect/reconnect logic
├── weather.py         # Open-Meteo API client with caching
├── time_utils.py      # NTP sync, timezone conversion, DST
├── display.py         # Screen rendering — layouts, text
├── st7735.py          # ST7735 display driver (SPI + framebuf)
├── icons.py           # Procedural weather icon drawing
├── city_config.py     # Load/save city list to local JSON file
├── web_server.py      # Non-blocking HTTP server for config UI
├── picoweather.html   # Web UI served by Pico for city configuration
└── cities.json        # Saved city config (created at runtime)
```

## Web-Based City Config

The Pico runs a built-in web server so you can configure cities from any browser on the same network.

**How it works:**
1. Pico W starts an HTTP server on port 80
2. Visit `http://<pico-ip>` from your phone or laptop
3. Search cities (uses Open-Meteo geocoding), add/remove, click Save
4. Cities are saved to `cities.json` on the Pico's flash
5. Display updates immediately — no reboot needed
6. If no `cities.json` exists, falls back to hardcoded `CITIES` in `config.py`

**No third-party accounts or services needed.**

The Pico's IP is shown on the LCD at startup.

## Setup Steps

1. **Flash MicroPython firmware** onto Pico W (hold BOOTSEL, drag .uf2 file)
2. **Edit `config.py`** — set `WIFI_SSID` and `WIFI_PASSWORD`
3. **Copy all `.py` and `.html` files** to the Pico W using Thonny or `mpremote`
4. **Power the Pico W** via any USB adapter — it starts automatically
5. **Configure cities** — visit `http://<pico-ip>` shown on the LCD

## Requirements from User

1. Wi-Fi SSID and password (stored in `config.py`)
2. USB power adapter (5V micro-USB)
3. Nothing else — no API keys, no server, no cloud setup
