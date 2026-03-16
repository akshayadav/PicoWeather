"""
PicoWeather - main entry point.
Displays time and weather for rotating cities on a Waveshare 1.8" LCD.
Runs a config web server so cities can be changed from a browser.
"""

import machine
import time
from config import (
    WIFI_SSID, WIFI_PASSWORD,
    CITY_ROTATE_SECONDS, WEATHER_FETCH_INTERVAL, NTP_SYNC_INTERVAL,
    SPI_ID, PIN_SCK, PIN_MOSI, PIN_CS, PIN_DC, PIN_RST, PIN_BL,
    SPI_BAUDRATE,
)
from st7735 import ST7735
import wifi
import weather
import time_utils
import display
import city_config
from web_server import WebServer


# Mutable state shared with web server callback
active_cities = []
cities_changed = False


def on_cities_changed(new_cities):
    """Called by web server when cities are saved."""
    global active_cities, cities_changed
    active_cities = new_cities
    cities_changed = True


def init_lcd():
    """Initialize the SPI bus and LCD display."""
    spi = machine.SPI(
        SPI_ID,
        baudrate=SPI_BAUDRATE,
        polarity=0,
        phase=0,
        sck=machine.Pin(PIN_SCK),
        mosi=machine.Pin(PIN_MOSI),
    )
    cs = machine.Pin(PIN_CS, machine.Pin.OUT)
    dc = machine.Pin(PIN_DC, machine.Pin.OUT)
    rst = machine.Pin(PIN_RST, machine.Pin.OUT)
    bl = machine.Pin(PIN_BL, machine.Pin.OUT)

    lcd = ST7735(spi, cs, dc, rst, bl)
    return lcd


def main():
    global active_cities, cities_changed

    # Enable watchdog: resets Pico if code hangs (RP2040 max is 8388ms)
    wdt = machine.WDT(timeout=8388)

    # Initialize display
    lcd = init_lcd()
    display.init_colors(lcd.rgb)
    display.draw_startup(lcd)
    wdt.feed()

    # Connect to Wi-Fi (feed watchdog during connect since it can take up to 20s)
    wifi_ok = wifi.connect(WIFI_SSID, WIFI_PASSWORD, timeout=20, wdt=wdt)
    wdt.feed()

    if wifi_ok:
        lcd.fill(display.Colors.BLACK)
        lcd.text("WiFi connected!", 12, 50, display.Colors.GREEN)
        ip = wifi.ip_address()
        if ip:
            lcd.text(ip, 20, 70, display.Colors.GRAY)
            lcd.text("Config: http://", 4, 90, display.Colors.CYAN)
            lcd.text(ip, 20, 100, display.Colors.CYAN)
        lcd.show()
        time.sleep(2)
    else:
        lcd.fill(display.Colors.BLACK)
        lcd.text("WiFi failed!", 20, 50, display.Colors.RED)
        lcd.text("Retrying...", 28, 70, display.Colors.YELLOW)
        lcd.show()
        time.sleep(2)

    wdt.feed()

    # Load cities from flash (falls back to config.py defaults)
    active_cities = city_config.load_cities()
    wdt.feed()

    # Start web server for city configuration
    server = WebServer(on_cities_changed=on_cities_changed)
    if wifi.is_connected():
        server.start(port=80)
    wdt.feed()

    # Sync NTP time
    ntp_ok = False
    if wifi.is_connected():
        for attempt in range(3):
            if time_utils.sync_ntp():
                ntp_ok = True
                break
            time.sleep(1)
    wdt.feed()

    # Initial weather fetch
    weather_data = {}
    if wifi.is_connected():
        weather_data = weather.fetch_all(active_cities, wdt=wdt)
        wdt.feed()

    # Main loop state
    current_city = 0
    last_rotate = time.time()
    last_weather_fetch = time.time()
    last_ntp_sync = time.time() if ntp_ok else 0
    last_display_update = 0

    while True:
        wdt.feed()
        now = time.time()

        # --- Poll web server for config requests ---
        server.poll()

        # --- Handle city config changes from web UI ---
        if cities_changed:
            cities_changed = False
            current_city = 0
            if wifi.is_connected():
                weather_data = weather.fetch_all(active_cities, wdt=wdt)
            wdt.feed()

        # --- Periodic: NTP sync ---
        if now - last_ntp_sync > NTP_SYNC_INTERVAL:
            if wifi.ensure_connected(WIFI_SSID, WIFI_PASSWORD):
                if time_utils.sync_ntp():
                    last_ntp_sync = now

        # --- Periodic: Weather fetch ---
        if now - last_weather_fetch > WEATHER_FETCH_INTERVAL:
            if wifi.ensure_connected(WIFI_SSID, WIFI_PASSWORD):
                weather_data = weather.fetch_all(active_cities, wdt=wdt)
                last_weather_fetch = now
                wdt.feed()

        # --- Rotate city ---
        if now - last_rotate >= CITY_ROTATE_SECONDS:
            current_city = (current_city + 1) % len(active_cities)
            last_rotate = now

        # --- Update display every second ---
        if now != last_display_update:
            last_display_update = now
            wifi_ok = wifi.is_connected()

            city = active_cities[current_city]
            city_name = city[0]
            city_weather = weather_data.get(city_name) or weather.get_cached(city_name)

            display.draw_header(lcd, wifi_ok)
            display.draw_city_weather(lcd, city, city_weather, lcd.rgb)
            display.draw_page_indicator(lcd, current_city, len(active_cities))
            lcd.show()

        time.sleep(0.1)


# Run
main()
