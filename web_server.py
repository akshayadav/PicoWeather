"""
Lightweight non-blocking HTTP server for PicoWeather city configuration.
Serves the config page and handles API requests.
"""

import socket
import json
import city_config


# Pre-read HTML file size for Content-Length header
try:
    import os
    _html_size = os.stat("picoweather.html")[6]
except:
    _html_size = 0


class WebServer:
    def __init__(self, on_cities_changed=None):
        """
        on_cities_changed: callback(new_cities_tuples) called when cities are saved.
        """
        self.sock = None
        self.on_cities_changed = on_cities_changed

    def start(self, port=80):
        """Start listening. Non-blocking."""
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("0.0.0.0", port))
        self.sock.listen(2)
        self.sock.setblocking(False)
        print("Web server on port {}".format(port))

    def stop(self):
        if self.sock:
            self.sock.close()
            self.sock = None

    def poll(self):
        """Call from main loop to handle any pending connections. Non-blocking."""
        if not self.sock:
            return

        try:
            cl, addr = self.sock.accept()
        except OSError:
            return  # no pending connection

        try:
            cl.settimeout(3)
            self._handle_client(cl)
        except Exception as e:
            print("Web error: {}".format(e))
        finally:
            cl.close()

    def _handle_client(self, cl):
        """Parse HTTP request and route to handler."""
        # Read request line and headers
        request_line = cl.readline().decode("utf-8").strip()
        if not request_line:
            return

        # Parse method and path
        parts = request_line.split(" ")
        if len(parts) < 2:
            return
        method = parts[0]
        path = parts[1]

        # Read headers, find Content-Length
        content_length = 0
        while True:
            line = cl.readline()
            if not line or line == b"\r\n":
                break
            if line.lower().startswith(b"content-length:"):
                content_length = int(line.split(b":")[1].strip())

        # Read body if present
        body = b""
        if content_length > 0:
            body = cl.read(content_length)

        # Route
        if path == "/" or path == "/index.html":
            self._serve_html(cl)
        elif path == "/api/cities" and method == "GET":
            self._get_cities(cl)
        elif path == "/api/cities" and method == "POST":
            self._save_cities(cl, body)
        else:
            self._send_response(cl, 404, "text/plain", "Not found")

    def _serve_html(self, cl):
        """Serve picoweather.html in chunks to conserve RAM."""
        try:
            cl.send(b"HTTP/1.0 200 OK\r\n")
            cl.send(b"Content-Type: text/html\r\n")
            if _html_size:
                cl.send("Content-Length: {}\r\n".format(_html_size).encode())
            cl.send(b"Connection: close\r\n\r\n")

            with open("picoweather.html", "r") as f:
                while True:
                    chunk = f.read(1024)
                    if not chunk:
                        break
                    cl.send(chunk.encode() if isinstance(chunk, str) else chunk)
        except Exception as e:
            print("HTML serve error: {}".format(e))

    def _get_cities(self, cl):
        """Return current cities as JSON."""
        cities = city_config.load_cities()
        data = json.dumps(city_config.cities_to_json(cities))
        self._send_response(cl, 200, "application/json", data)

    def _save_cities(self, cl, body):
        """Save posted cities JSON and notify callback."""
        try:
            city_list = json.loads(body)

            if not isinstance(city_list, list):
                self._send_response(cl, 400, "application/json",
                                    '{"error":"Expected a list"}')
                return

            if len(city_list) > 10:
                self._send_response(cl, 400, "application/json",
                                    '{"error":"Max 10 cities"}')
                return

            city_config.save_cities(city_list)

            # Convert to tuples and notify main loop
            if self.on_cities_changed:
                tuples = []
                for c in city_list:
                    tuples.append((
                        c["name"], c["display_name"],
                        c["latitude"], c["longitude"],
                        c["utc_offset_hours"], c["utc_offset_minutes"],
                        c["uses_dst"],
                    ))
                self.on_cities_changed(tuples)

            self._send_response(cl, 200, "application/json",
                                '{"ok":true,"count":' + str(len(city_list)) + '}')
        except (ValueError, KeyError) as e:
            self._send_response(cl, 400, "application/json",
                                '{{"error":"{}"}}'.format(e))

    def _send_response(self, cl, status, content_type, body):
        status_text = {200: "OK", 400: "Bad Request", 404: "Not Found"}.get(status, "OK")
        cl.send("HTTP/1.0 {} {}\r\n".format(status, status_text).encode())
        cl.send("Content-Type: {}\r\n".format(content_type).encode())
        cl.send("Content-Length: {}\r\n".format(len(body)).encode())
        cl.send(b"Access-Control-Allow-Origin: *\r\n")
        cl.send(b"Connection: close\r\n\r\n")
        cl.send(body.encode() if isinstance(body, str) else body)
