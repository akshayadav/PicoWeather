"""
Simple weather icons as framebuf bitmaps for the ST7735 display.
Each icon is 24x24 pixels, drawn procedurally to save memory.
"""


def draw_clear(fb, x, y, color_sun):
    """Sun icon."""
    # Center circle (sun body)
    cx, cy, r = x + 12, y + 12, 5
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                fb.pixel(cx + dx, cy + dy, color_sun)
    # Rays
    for i in range(8):
        import math
        angle = i * 3.14159 / 4
        x1 = int(cx + 8 * math.cos(angle))
        y1 = int(cy + 8 * math.sin(angle))
        x2 = int(cx + 11 * math.cos(angle))
        y2 = int(cy + 11 * math.sin(angle))
        fb.line(x1, y1, x2, y2, color_sun)


def _draw_cloud(fb, x, y, color):
    """Helper: draw a cloud shape."""
    # Simple cloud: two overlapping filled circles + rectangle
    for dx in range(-5, 6):
        for dy in range(-4, 1):
            if dx * dx + dy * dy <= 25:
                fb.pixel(x + 8 + dx, y + 14 + dy, color)
    for dx in range(-4, 5):
        for dy in range(-3, 1):
            if dx * dx + dy * dy <= 16:
                fb.pixel(x + 14 + dx, y + 12 + dy, color)
    fb.fill_rect(x + 4, y + 14, 14, 4, color)


def draw_cloudy(fb, x, y, color_sun, color_cloud):
    """Partly cloudy: small sun + cloud."""
    # Small sun peeking out
    cx, cy, r = x + 7, y + 8, 4
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                fb.pixel(cx + dx, cy + dy, color_sun)
    _draw_cloud(fb, x, y, color_cloud)


def draw_overcast(fb, x, y, color_cloud):
    """Overcast: just a cloud."""
    _draw_cloud(fb, x, y, color_cloud)


def draw_rain(fb, x, y, color_cloud, color_rain):
    """Rain: cloud + rain drops."""
    _draw_cloud(fb, x, y, color_cloud)
    # Rain drops
    for i in range(3):
        rx = x + 6 + i * 5
        fb.line(rx, y + 19, rx - 1, y + 22, color_rain)


def draw_drizzle(fb, x, y, color_cloud, color_rain):
    """Drizzle: cloud + small dots."""
    _draw_cloud(fb, x, y, color_cloud)
    for i in range(3):
        fb.pixel(x + 7 + i * 4, y + 20, color_rain)
        fb.pixel(x + 9 + i * 4, y + 22, color_rain)


def draw_snow(fb, x, y, color_cloud, color_snow):
    """Snow: cloud + snowflakes."""
    _draw_cloud(fb, x, y, color_cloud)
    for i in range(3):
        sx = x + 6 + i * 5
        sy = y + 21
        fb.pixel(sx, sy, color_snow)
        fb.pixel(sx - 1, sy - 1, color_snow)
        fb.pixel(sx + 1, sy - 1, color_snow)
        fb.pixel(sx - 1, sy + 1, color_snow)
        fb.pixel(sx + 1, sy + 1, color_snow)


def draw_storm(fb, x, y, color_cloud, color_bolt):
    """Thunderstorm: cloud + lightning bolt."""
    _draw_cloud(fb, x, y, color_cloud)
    # Lightning bolt
    fb.line(x + 12, y + 18, x + 10, y + 21, color_bolt)
    fb.line(x + 10, y + 21, x + 13, y + 21, color_bolt)
    fb.line(x + 13, y + 21, x + 11, y + 24, color_bolt)


def draw_moon(fb, x, y, color_moon):
    """Crescent moon icon for clear nights."""
    cx, cy, r = x + 12, y + 12, 7
    # Draw filled circle for moon
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                fb.pixel(cx + dx, cy + dy, color_moon)
    # Cut out a circle offset to the right to make crescent
    cut_cx = cx + 5
    cut_r = 6
    for dx in range(-cut_r, cut_r + 1):
        for dy in range(-cut_r, cut_r + 1):
            if dx * dx + dy * dy <= cut_r * cut_r:
                px, py = cut_cx + dx, cy + dy
                if 0 <= px - x < 24 and 0 <= py - y < 24:
                    fb.pixel(px, py, 0)  # black to cut out


def draw_cloudy_night(fb, x, y, color_moon, color_cloud):
    """Partly cloudy night: small moon + cloud."""
    # Small moon peeking out
    cx, cy, r = x + 7, y + 7, 4
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                fb.pixel(cx + dx, cy + dy, color_moon)
    cut_cx = cx + 3
    cut_r = 3
    for dx in range(-cut_r, cut_r + 1):
        for dy in range(-cut_r, cut_r + 1):
            if dx * dx + dy * dy <= cut_r * cut_r:
                fb.pixel(cut_cx + dx, cy + dy, 0)
    _draw_cloud(fb, x, y, color_cloud)


def draw_fog(fb, x, y, color):
    """Fog: horizontal lines."""
    for i in range(4):
        fb.hline(x + 3, y + 8 + i * 4, 18, color)


def draw_icon(fb, icon_key, x, y, rgb_fn):
    """
    Draw a weather icon at position (x, y).
    rgb_fn: function to convert (r,g,b) to display color.
    """
    yellow = rgb_fn(255, 220, 0)
    moon_color = rgb_fn(220, 220, 180)
    white = rgb_fn(255, 255, 255)
    gray = rgb_fn(180, 180, 180)
    blue = rgb_fn(100, 150, 255)
    bolt = rgb_fn(255, 255, 0)

    if icon_key == "clear":
        draw_clear(fb, x, y, yellow)
    elif icon_key == "clear_night":
        draw_moon(fb, x, y, moon_color)
    elif icon_key == "cloudy":
        draw_cloudy(fb, x, y, yellow, gray)
    elif icon_key == "cloudy_night":
        draw_cloudy_night(fb, x, y, moon_color, gray)
    elif icon_key == "overcast":
        draw_overcast(fb, x, y, gray)
    elif icon_key == "rain":
        draw_rain(fb, x, y, gray, blue)
    elif icon_key == "drizzle":
        draw_drizzle(fb, x, y, gray, blue)
    elif icon_key == "snow":
        draw_snow(fb, x, y, gray, white)
    elif icon_key == "storm":
        draw_storm(fb, x, y, gray, bolt)
    elif icon_key == "fog":
        draw_fog(fb, x, y, gray)
    else:
        draw_clear(fb, x, y, yellow)
