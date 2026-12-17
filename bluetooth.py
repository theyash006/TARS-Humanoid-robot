"""Bluetooth RFCOMM command server for Android smartphone remote control."""

import logging
import socket
import threading
from typing import Callable, Optional

logger = logging.getLogger(__name__)


class BluetoothServer:
    """Accepts newline-delimited commands: FORWARD, BACKWARD, LEFT, RIGHT, STOP, FOLD, UNFOLD, VOICE MODE, SLEEP, WAKE UP."""

    def __init__(self, on_command: Callable[[str], None], channel: int = 1):
        self.on_command = on_command
        self.channel = channel
        self.connected = False
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        if not hasattr(socket, "AF_BLUETOOTH"):
            logger.info("AF_BLUETOOTH not supported on this OS; Bluetooth server in standby.")
            return
        self._thread = threading.Thread(target=self._serve_loop, daemon=True)
        self._thread.start()

    def _serve_loop(self) -> None:
        try:
            server = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
            server.bind((socket.BDADDR_ANY, self.channel))
            server.listen(1)
            server.settimeout(1.0)
            logger.info("Bluetooth RFCOMM server listening on channel %d", self.channel)
        except Exception as exc:
            logger.warning("Bluetooth RFCOMM bind failed (%s).", exc)
            return

        try:
            while not self._stop_event.is_set():
                try:
                    client, addr = server.accept()
                except socket.timeout:
                    continue
                self.connected = True
                logger.info("Bluetooth client connected: %s", addr)
                try:
                    client.settimeout(1.0)
                    while not self._stop_event.is_set():
                        try:
                            raw = client.recv(1024)
                            if not raw:
                                break
                            for line in raw.decode("utf-8", errors="ignore").splitlines():
                                cmd = line.strip().upper()
                                if cmd:
                                    self.on_command(cmd)
                        except socket.timeout:
                            continue
                finally:
                    client.close()
                    self.connected = False
                    logger.info("Bluetooth client disconnected.")
        finally:
            server.close()

    def stop(self) -> None:
        self._stop_event.set()
