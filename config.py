# Wi-Fi credentials
WIFI_SSID = "ADD_WIFI_NAME"
WIFI_PASSWORD = "ADD_PASSWORD_HERE"

# Cities: (name, display_name, latitude, longitude, utc_offset_hours, utc_offset_minutes, uses_dst)
CITIES = [
    ("Indore",      "Indore, India",    22.72,  75.86,   5, 30, False),
    ("Idaho Falls", "Idaho Falls, ID",  43.49, -112.03, -7,  0, True),
    ("Santa Clara", "Santa Clara, CA",  37.35, -121.95, -8,  0, True),
    ("Ahmedabad",   "Ahmedabad, India", 23.02,  72.57,   5, 30, False),
    ("Palo Alto",   "Palo Alto, CA",    37.44, -122.14, -8,  0, True),
]

# US DST: 2nd Sunday of March to 1st Sunday of November
# When DST is active, offset shifts +1 hour
# Idaho Falls: MST=-7 / MDT=-6
# Santa Clara & Palo Alto: PST=-8 / PDT=-7

# Display settings
CITY_ROTATE_SECONDS = 5
WEATHER_FETCH_INTERVAL = 900   # 15 minutes
NTP_SYNC_INTERVAL = 21600      # 6 hours

# Display pins (Waveshare 1.8" LCD default for Pico)
SPI_ID = 1
PIN_SCK = 10
PIN_MOSI = 11
PIN_CS = 9
PIN_DC = 8
PIN_RST = 12
PIN_BL = 13
SPI_BAUDRATE = 20_000_000
