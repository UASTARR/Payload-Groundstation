import math
import threading
import time
from collections import deque

GPS_TRAIL_MAX = 400


def latlon_to_local_m(lat: float, lon: float, origin_lat: float, origin_lon: float) -> tuple[float, float]:
    lat_rad = math.radians(origin_lat)
    dlat = lat - origin_lat
    dlon = lon - origin_lon
    north = dlat * 111_320.0
    east = dlon * 111_320.0 * math.cos(lat_rad)
    return east, north


class LinkState:
    def __init__(self):
        self.lock = threading.Lock()
        self.connected = False
        self.port: str | None = None
        self.baud: int | None = None
        self.packet = None
        self.last_rx_monotonic = 0.0
        self.packet_count = 0
        self.error_count = 0
        self.rate_hz = 0.0
        self.gps_trail = deque(maxlen=GPS_TRAIL_MAX)
        self.gps_origin = None

    def set_connection(self, connected: bool, port: str | None = None, baud: int | None = None):
        with self.lock:
            self.connected = connected
            self.port = port
            self.baud = baud
            if not connected:
                self.packet = None
                self.last_rx_monotonic = 0.0

    def update_packet(self, pkt: dict):
        with self.lock:
            now = time.monotonic()
            if self.last_rx_monotonic > 0:
                dt = now - self.last_rx_monotonic
                if dt > 0:
                    instant = 1.0 / dt
                    self.rate_hz = 0.85 * self.rate_hz + 0.15 * instant if self.rate_hz else instant
            self.last_rx_monotonic = now
            self.packet = pkt
            self.packet_count += 1

            if pkt["gps_fix"]:
                lat, lon = pkt["lat"], pkt["lon"]
                if self.gps_origin is None:
                    self.gps_origin = (lat, lon)
                self.gps_trail.append((lat, lon, pkt["gps_alt_m"]))

    def increment_errors(self):
        with self.lock:
            self.error_count += 1

    def snapshot(self) -> dict:
        with self.lock:
            age = time.monotonic() - self.last_rx_monotonic if self.last_rx_monotonic else None
            return {
                "connected": self.connected,
                "port": self.port,
                "baud": self.baud,
                "packet": dict(self.packet) if self.packet else None,
                "age_s": age,
                "packet_count": self.packet_count,
                "error_count": self.error_count,
                "rate_hz": self.rate_hz,
                "gps_trail": list(self.gps_trail),
                "gps_origin": self.gps_origin,
            }
