"""
Wi-Fi connection manager with auto-reconnect for Pico W.
"""

import network
import time


wlan = network.WLAN(network.STA_IF)


def connect(ssid, password, timeout=15, wdt=None):
    """Connect to Wi-Fi. Returns True if connected."""
    wlan.active(True)

    if wlan.isconnected():
        return True

    wlan.connect(ssid, password)

    start = time.time()
    while time.time() - start < timeout:
        status = wlan.status()
        if status == 3:  # CYW43_LINK_JOIN (connected + IP)
            return True
        if status < 0:   # connection failed
            break
        if wdt:
            wdt.feed()
        time.sleep(0.5)

    return wlan.isconnected()


def is_connected():
    return wlan.isconnected()


def ensure_connected(ssid, password, max_retries=3):
    """Ensure Wi-Fi is connected, reconnecting if needed. Returns True if connected."""
    for attempt in range(max_retries):
        if is_connected():
            return True
        # Deactivate and reactivate on retries to reset the radio
        if attempt > 0:
            wlan.active(False)
            time.sleep(1)
        if connect(ssid, password):
            return True
        time.sleep(2 ** attempt)  # backoff: 1s, 2s, 4s

    return False


def ip_address():
    if wlan.isconnected():
        return wlan.ifconfig()[0]
    return None


def disconnect():
    wlan.disconnect()
    wlan.active(False)
