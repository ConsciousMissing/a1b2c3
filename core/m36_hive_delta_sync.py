import hashlib
import hmac
import json
import time
import zlib
from typing import Any, Dict, List


class HiveDeltaSyncProtocol:
    """HMAC-SHA256 authenticated LAN peer beacons and zlib-compressed ACT-R memory delta sync."""

    def __init__(self, node_id: str, shared_secret: str) -> None:
        if not shared_secret:
            raise ValueError("shared_secret must not be empty")
        self.node_id = node_id
        self._secret = shared_secret.encode("utf-8")
        self.verified_peers: Dict[str, Dict[str, Any]] = {}

    def _sign(self, payload_bytes: bytes) -> str:
        return hmac.new(self._secret, payload_bytes, hashlib.sha256).hexdigest()

    def build_peer_beacon(self, role: str = "pocket_android", port: int = 8767, ts: float | None = None) -> bytes:
        body = {
            "node_id": self.node_id,
            "role": role,
            "port": int(port),
            "ts": round(time.time() if ts is None else float(ts), 3),
        }
        raw = json.dumps(body, sort_keys=True).encode("utf-8")
        return json.dumps({"body": body, "sig": self._sign(raw)}, sort_keys=True).encode("utf-8")

    def verify_peer_beacon(self, datagram: bytes, max_skew_s: float = 30.0, now: float | None = None) -> bool:
        try:
            envelope = json.loads(datagram.decode("utf-8"))
            body = envelope["body"]
            sig = str(envelope["sig"])
        except Exception:
            return False
        raw = json.dumps(body, sort_keys=True).encode("utf-8")
        if not hmac.compare_digest(self._sign(raw), sig):
            return False
        cur = time.time() if now is None else float(now)
        if abs(cur - float(body.get("ts", 0.0))) > max_skew_s:
            return False
        peer_id = str(body.get("node_id", ""))
        if peer_id and peer_id != self.node_id:
            self.verified_peers[peer_id] = dict(body)
        return True

    def pack_memory_delta(self, records: List[Dict[str, Any]]) -> bytes:
        raw = json.dumps({"source": self.node_id, "records": records}, sort_keys=True).encode("utf-8")
        compressed = zlib.compress(raw, level=6)
        header = json.dumps({"sig": self._sign(compressed), "raw_len": len(raw)}).encode("utf-8")
        return header + b"\n" + compressed

    def unpack_memory_delta(self, bundle: bytes) -> List[Dict[str, Any]]:
        header_bytes, compressed = bundle.split(b"\n", 1)
        header = json.loads(header_bytes.decode("utf-8"))
        if not hmac.compare_digest(self._sign(compressed), str(header.get("sig", ""))):
            raise ValueError("Invalid HMAC signature on Hive memory delta bundle")
        payload = json.loads(zlib.decompress(compressed).decode("utf-8"))
        return list(payload.get("records", []))
