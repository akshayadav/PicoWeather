# PicoWeather

Standalone weather station: Raspberry Pi Pico W + Waveshare 1.8" LCD (ST7735S, 160x128).
Displays local time and weather for configurable cities, rotating every 5 seconds.

## Tech Stack

- **Language:** MicroPython (runs on Pico W, not CPython)
- **Weather:** Open-Meteo API (free, no key)
- **Time:** NTP via `ntptime` (UTC offsets + US DST calculated in code)
- **Display:** Custom ST7735 driver using `framebuf` (RGB565)
- **Config UI:** Built-in HTTP server on the Pico — visit its IP to add/remove cities from a browser

## Hardware

- Pico W (not Pico 2 W) — 264KB RAM
- Waveshare 1.8" LCD plugs directly onto Pico header (SPI1: GP8-GP13)
- Power: 5V micro-USB

## File Map

| File | Purpose |
|------|---------|
| `main.py` | Entry point — display loop + web server polling |
| `config.py` | Wi-Fi creds, default city list, pin/timing constants |
| `wifi.py` | Connect/reconnect with backoff |
| `weather.py` | Open-Meteo client with caching |
| `time_utils.py` | NTP sync, timezone/DST conversion |
| `display.py` | Screen rendering (header, city weather, page indicator) |
| `st7735.py` | ST7735 SPI display driver |
| `icons.py` | Procedural weather icon drawing |
| `city_config.py` | Load/save cities to `cities.json` on flash |
| `web_server.py` | Non-blocking HTTP server for config UI |
| `picoweather.html` | Web UI served by Pico for city configuration |
| `PLAN.md` | Detailed project plan (architecture, layout, APIs) |

## Key Constraints

- **RAM is limited (264KB)** — avoid loading large strings into memory; serve HTML in chunks
- **WDT timeout is 8388ms** (RP2040 max) — feed the watchdog in any long operation
- **MicroPython, not CPython** — use `urequests`, `ujson`, `machine`, `network` modules
- **No `requests` library** — use `urequests` (no session support, must `.close()` responses)
- **Only US DST rules** are implemented — non-US DST cities will show wrong time during transitions
- `config.py` contains Wi-Fi credentials — do not commit to public repos
