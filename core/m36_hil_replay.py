import json
import sqlite3
from typing import Any, Dict, List

from core.bridges.custom_formula import AllostaticWaveKernel
from core.uart_bridge import build_motor_packet


class HILTraceReplayEngine:
    """Records COBS UART traces in SQLite and replays them against AllostaticWaveKernel & E-STOP gates."""

    def __init__(self, db_path: str = ":memory:") -> None:
        self.db_path = db_path
        self._conn = sqlite3.connect(db_path)
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS hil_frames ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, battery_pct REAL, "
            "temp_c REAL, plugged INTEGER, estop INTEGER, actuator_json TEXT, cobs_hex TEXT)"
        )
        self._conn.commit()

    def record_frame(
        self, ts: float, battery_pct: float, temp_c: float,
        plugged: bool, estop_engaged: bool, actuator_cmd: List[float],
    ) -> str:
        cobs_hex = build_motor_packet(actuator_cmd, estop_engaged=estop_engaged).hex()
        self._conn.execute(
            "INSERT INTO hil_frames (ts, battery_pct, temp_c, plugged, estop, actuator_json, cobs_hex) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (float(ts), float(battery_pct), float(temp_c), int(plugged), int(estop_engaged),
             json.dumps([float(x) for x in actuator_cmd]), cobs_hex),
        )
        self._conn.commit()
        return cobs_hex

    def replay_all(self) -> Dict[str, Any]:
        kernel = AllostaticWaveKernel()
        rows = self._conn.execute(
            "SELECT id, ts, battery_pct, temp_c, plugged, estop, actuator_json, cobs_hex "
            "FROM hil_frames ORDER BY id ASC"
        ).fetchall()
        results = []
        estop_zero_violations = 0
        for row_id, ts, pct, temp, plugged_int, estop_int, act_json, cobs_hex in rows:
            act = json.loads(act_json)
            estop = bool(estop_int)
            drive = kernel.evaluate(pct=pct, temp=temp, plugged=bool(plugged_int), now=ts)
            expected_hex = build_motor_packet(act, estop_engaged=estop).hex()
            if estop and cobs_hex != build_motor_packet([0.0] * len(act), estop_engaged=True).hex():
                estop_zero_violations += 1
            results.append({
                "frame_id": row_id,
                "state": drive["state"],
                "psi": drive["psi"],
                "max_motor_duty": drive["max_motor_duty"],
                "packet_verified": cobs_hex == expected_hex,
            })
        return {
            "frames_replayed": len(results),
            "estop_zero_violations": estop_zero_violations,
            "all_packets_verified": all(r["packet_verified"] for r in results),
            "frames": results,
        }

    def close(self) -> None:
        self._conn.close()
