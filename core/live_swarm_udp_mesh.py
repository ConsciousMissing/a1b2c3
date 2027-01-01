import os
import socket
import threading
import time
from typing import Any, Dict, Optional

class LiveSwarmUDPMesh:
    """Real-time non-blocking UDP socket broadcaster & listener for SwarmCuriosityEngine."""

    def __init__(
        self,
        bridge_ref: Any,
        port: Optional[int] = None,
        broadcast_addr: str = "255.255.255.255",
        interval_sec: float = 3.0,
    ):
        self.bridge = bridge_ref
        self.port = int(port or os.getenv("AUREN_SWARM_PORT", "8767"))
        self.broadcast_addr = broadcast_addr
        self.interval_sec = interval_sec
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._sock: Optional[socket.socket] = None
        self.packets_sent: int = 0
        self.packets_received: int = 0
        self.last_error: Optional[str] = None

    def start(self) -> bool:
        if self._thread and self._thread.is_alive():
            return True
        self._stop_event.clear()
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            except OSError:
                pass
            sock.bind(("0.0.0.0", self.port))
            sock.settimeout(0.25)
            self._sock = sock
        except OSError as exc:
            self.last_error = str(exc)
            return False

        self._thread = threading.Thread(target=self._loop, name="auren-swarm-udp", daemon=True)
        self._thread.start()
        return True

    def _loop(self) -> None:
        next_tx = time.time() + self.interval_sec
        while not self._stop_event.is_set() and self._sock is not None:
            now = time.time()
            if now >= next_tx:
                self.broadcast_once()
                next_tx = now + self.interval_sec
            try:
                data, _ = self._sock.recvfrom(4096)
                if data:
                    self.packets_received += 1
                    self.bridge.swarm.ingest_peer_beacon(data, self.bridge.slam)
            except socket.timeout:
                continue
            except OSError:
                break

    def broadcast_once(self, target_addr: Optional[str] = None) -> int:
        if self._sock is None:
            return 0
        try:
            step = self.bridge.coordinate_swarm_step()
            beacon = self.bridge.swarm.build_beacon(self.bridge.slam, mode=step["mode"])
            dest = (target_addr or self.broadcast_addr, self.port)
            sent = self._sock.sendto(beacon, dest)
            self.packets_sent += 1
            return sent
        except OSError as exc:
            self.last_error = str(exc)
            return 0

    def status(self) -> Dict[str, Any]:
        return {
            "running": bool(self._thread and self._thread.is_alive()),
            "port": self.port,
            "node_id": self.bridge.swarm.node_id,
            "peers_known": len(self.bridge.swarm.peers),
            "packets_sent": self.packets_sent,
            "packets_received": self.packets_received,
            "last_error": self.last_error,
        }

    def stop(self) -> None:
        self._stop_event.set()
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
            self._sock = None
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)
