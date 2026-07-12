import threading
import time

import serial

from link_state import LinkState
from telem_decode import parse_packet, sync_packet

RECONNECT_DELAY_S = 2.0


class SerialService:
    def __init__(self, state: LinkState):
        self.state = state
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._requested_port: str | None = None
        self._requested_baud = 115200
        self._lock = threading.Lock()

    def connect(self, port: str, baud: int = 115200):
        with self._lock:
            self._requested_port = port
            self._requested_baud = baud
            self._stop_event.clear()
            if self._thread is None or not self._thread.is_alive():
                self._thread = threading.Thread(target=self._run, daemon=True)
                self._thread.start()

    def disconnect(self):
        with self._lock:
            self._requested_port = None
        self._stop_event.set()
        self.state.set_connection(False)

    def _run(self):
        ser = None
        active_port = None
        active_baud = 115200

        while not self._stop_event.is_set():
            with self._lock:
                port = self._requested_port
                baud = self._requested_baud

            if port is None:
                if ser is not None:
                    try:
                        ser.close()
                    except Exception:
                        pass
                    ser = None
                self.state.set_connection(False)
                time.sleep(0.2)
                continue

            try:
                if ser is None or not ser.is_open or port != active_port or baud != active_baud:
                    if ser is not None:
                        try:
                            ser.close()
                        except Exception:
                            pass
                    ser = serial.Serial(port, baud, timeout=0.5)
                    active_port = port
                    active_baud = baud
                    self.state.set_connection(True, port, baud)

                raw = sync_packet(ser.read)
                if raw is None:
                    continue
                try:
                    pkt = parse_packet(raw)
                    self.state.update_packet(pkt)
                except ValueError:
                    self.state.increment_errors()
            except (serial.SerialException, OSError):
                self.state.set_connection(False)
                if ser is not None:
                    try:
                        ser.close()
                    except Exception:
                        pass
                    ser = None
                time.sleep(RECONNECT_DELAY_S)

        if ser is not None:
            try:
                ser.close()
            except Exception:
                pass
        self.state.set_connection(False)
