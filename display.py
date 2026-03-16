"""
Display rendering for PicoWeather.
Draws weather cards on the ST7735 LCD.
"""

import time
from icons import draw_icon
import time_utils


# Color palette (will be initialized with lcd.rgb)
class Colors:
    BLACK = 0
    WHITE = 0
    YELLOW = 0
    CYAN = 0
    GREEN = 0
    RED = 0
    GRAY = 0
    DARK_GRAY = 0
    BLUE = 0
    ORANGE = 0


def init_colors(rgb):
    """Initialize color palette using the display's rgb() function."""
    Colors.BLACK = rgb(0, 0, 0)
    Colors.WHITE = rgb(255, 255, 255)
    Colors.YELLOW = rgb(255, 220, 0)
    Colors.CYAN = rgb(0, 220, 255)
    Colors.GREEN = rgb(0, 220, 0)
    Colors.RED = rgb(220, 50, 50)
    Colors.GRAY = rgb(150, 150, 150)
    Colors.DARK_GRAY = rgb(60, 60, 60)
    Colors.BLUE = rgb(50, 100, 220)
    Colors.ORANGE = rgb(255, 160, 0)


def draw_header(lcd, wifi_ok):
    """Draw top header bar."""
    lcd.fill_rect(0, 0, 160, 12, Colors.DARK_GRAY)
    lcd.text("PicoWeather", 4, 2, Colors.CYAN, Colors.DARK_GRAY)

    # Wi-Fi indicator (4 chars * 8px = 32px, so start at 160-32=128... but need margin)
    if wifi_ok:
        lcd.text("OK", 144, 2, Colors.GREEN, Colors.DARK_GRAY)
    else:
        lcd.text("--", 144, 2, Colors.RED, Colors.DARK_GRAY)


def draw_city_weather(lcd, city_tuple, weather_data, rgb_fn):
    """
    Draw a single city weather card (full screen view).
    city_tuple: (name, display_name, lat, lon, utc_h, utc_m, uses_dst)
    weather_data: dict from weather.py or None
    """
    name, display_name, lat, lon, utc_h, utc_m, uses_dst = city_tuple

    # Get local time for this city
    yr, mo, dy, hr, mi, sec, wd = time_utils.city_time(utc_h, utc_m, uses_dst)

    # City name area (below header)
    lcd.fill_rect(0, 14, 160, 14, Colors.BLACK)
    # Truncate display name if too long
    dname = display_name if len(display_name) <= 20 else display_name[:20]
    lcd.text(dname, 4, 16, Colors.WHITE)

    # Time and date
    lcd.fill_rect(0, 30, 160, 20, Colors.BLACK)
    time_str = time_utils.format_time(hr, mi, sec)
    lcd.text(time_str, 4, 32, Colors.YELLOW)

    date_str = time_utils.format_date_short(mo, dy, wd)
    lcd.text(date_str, 76, 32, Colors.GRAY)

    # Separator line
    lcd.hline(4, 50, 152, Colors.DARK_GRAY)

    # Weather area
    lcd.fill_rect(0, 52, 160, 60, Colors.BLACK)

    if weather_data:
        temp = weather_data["temp"]
        wind = weather_data["wind"]
        desc = weather_data["description"]
        icon_key = weather_data["icon"]

        # Switch to night icons between 7 PM and 6 AM local time
        is_night = hr >= 19 or hr < 6
        if is_night:
            if icon_key == "clear":
                icon_key = "clear_night"
            elif icon_key == "cloudy":
                icon_key = "cloudy_night"

        # Weather icon (24x24)
        draw_icon(lcd.fb, icon_key, 8, 56, rgb_fn)

        # Temperature (large-ish, using default 8x8 font)
        temp_str = "{:.0f}'C".format(temp)
        lcd.text(temp_str, 42, 58, Colors.WHITE)

        # Description
        lcd.text(desc, 42, 72, Colors.CYAN)

        # Wind
        wind_str = "Wind: {:.0f} km/h".format(wind)
        lcd.text(wind_str, 42, 86, Colors.GRAY)

        # Cache age
        age = weather_data.get("time", 0)
        if age:
            mins_ago = (time.time() - age) // 60
            if mins_ago < 1:
                age_str = "Just now"
            else:
                age_str = "{}m ago".format(int(mins_ago))
            lcd.text(age_str, 4, 100, Colors.DARK_GRAY)
    else:
        lcd.text("No weather data", 10, 66, Colors.RED)
        lcd.text("Fetching...", 10, 80, Colors.GRAY)


def draw_page_indicator(lcd, current, total):
    """Draw page dots at the bottom of the screen."""
    lcd.fill_rect(0, 116, 160, 12, Colors.BLACK)

    # City index
    idx_str = "{}/{}".format(current + 1, total)
    lcd.text(idx_str, 130, 118, Colors.DARK_GRAY)

    # Dots
    dot_spacing = 10
    total_width = total * dot_spacing
    start_x = (120 - total_width) // 2
    for i in range(total):
        x = start_x + i * dot_spacing + 4
        y = 120
        if i == current:
            lcd.fill_rect(x, y, 5, 5, Colors.CYAN)
        else:
            lcd.fill_rect(x, y, 5, 5, Colors.DARK_GRAY)


def draw_startup(lcd):
    """Draw startup/loading screen."""
    lcd.fill(Colors.BLACK)
    lcd.text("PicoWeather", 32, 30, Colors.CYAN)
    lcd.text("Starting...", 32, 50, Colors.GRAY)
    lcd.text("Connecting WiFi", 16, 75, Colors.YELLOW)
    lcd.show()


def draw_error(lcd, msg1, msg2=""):
    """Draw error screen."""
    lcd.fill(Colors.BLACK)
    lcd.text("ERROR", 56, 30, Colors.RED)
    lcd.text(msg1, 4, 55, Colors.WHITE)
    if msg2:
        lcd.text(msg2, 4, 70, Colors.GRAY)
    lcd.show()
