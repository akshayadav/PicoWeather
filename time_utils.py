"""
Time utilities: NTP sync, timezone conversion, DST calculation.
"""

import ntptime
import time
import machine


_last_ntp_sync = 0


def sync_ntp():
    """Sync RTC to NTP. Returns True on success."""
    global _last_ntp_sync
    try:
        ntptime.settime()
        _last_ntp_sync = time.time()
        return True
    except Exception:
        return False


def last_sync_age():
    """Seconds since last successful NTP sync."""
    if _last_ntp_sync == 0:
        return -1
    return time.time() - _last_ntp_sync


def utc_now():
    """Return current UTC time as (year, month, day, hour, minute, second, weekday, yearday)."""
    return time.localtime()


def _day_of_week(year, month, day):
    """Zeller's formula: returns 0=Monday .. 6=Sunday."""
    t = time.mktime((year, month, day, 0, 0, 0, 0, 0))
    return time.localtime(t)[6]


def _nth_sunday(year, month, n):
    """Find the nth Sunday of a given month (1-indexed)."""
    count = 0
    for day in range(1, 32):
        try:
            dow = _day_of_week(year, month, day)
            if dow == 6:  # Sunday
                count += 1
                if count == n:
                    return day
        except:
            break
    return None


def is_us_dst(year, month, day, hour_utc, utc_offset_hours):
    """
    Check if US DST is active.
    DST: 2nd Sunday of March 2:00 AM local -> 1st Sunday of November 2:00 AM local.
    """
    # DST runs March to November
    if month < 3 or month > 11:
        return False
    if month > 3 and month < 11:
        return True

    # March: DST starts 2nd Sunday at 2:00 AM local (standard time)
    dst_start_day = _nth_sunday(year, 3, 2)
    if month == 3:
        if day < dst_start_day:
            return False
        if day > dst_start_day:
            return True
        # On the start day, DST kicks in at 2:00 AM local standard time
        # 2:00 AM local standard = 2:00 - offset in UTC
        local_hour = hour_utc + utc_offset_hours
        return local_hour >= 2

    # November: DST ends 1st Sunday at 2:00 AM local (daylight time)
    dst_end_day = _nth_sunday(year, 11, 1)
    if month == 11:
        if day < dst_end_day:
            return True
        if day > dst_end_day:
            return False
        # On the end day, DST ends at 2:00 AM daylight time = 2:00 AM at (offset+1)
        local_hour = hour_utc + utc_offset_hours + 1
        return local_hour < 2

    return False


def city_time(utc_offset_hours, utc_offset_minutes, uses_dst):
    """
    Get local time for a city given its UTC offset and DST flag.
    Returns (year, month, day, hour, minute, second, weekday).
    """
    now = time.time()
    utc = time.localtime(now)
    year, month, day, hour, minute, second, weekday, _ = utc

    # Calculate total offset in minutes
    offset_min = utc_offset_hours * 60 + utc_offset_minutes

    # Check DST
    if uses_dst and is_us_dst(year, month, day, hour, utc_offset_hours):
        offset_min += 60  # add 1 hour for DST

    # Apply offset
    local_ts = now + offset_min * 60
    local = time.localtime(local_ts)

    return local[0], local[1], local[2], local[3], local[4], local[5], local[6]


def format_time(hour, minute, second):
    """Format time as HH:MM:SS."""
    return "{:02d}:{:02d}:{:02d}".format(hour, minute, second)


def format_time_short(hour, minute):
    """Format time as HH:MM."""
    return "{:02d}:{:02d}".format(hour, minute)


def format_date(year, month, day):
    """Format date as YYYY-MM-DD."""
    return "{:04d}-{:02d}-{:02d}".format(year, month, day)


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def format_date_nice(month, day, weekday):
    """Format date as 'Wed, Mar 11'."""
    return "{}, {} {}".format(DAYS[weekday], MONTHS[month - 1], day)


def format_date_short(month, day, weekday):
    """Format date as 'Wed Mar11' — fits in 10 chars (80px)."""
    return "{} {} {}".format(DAYS[weekday], MONTHS[month - 1], day)
