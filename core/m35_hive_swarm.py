import json
import sqlite3
import time
from pathlib import Path
from typing import Dict, Any, List, Optional

AUREN_DIR = Path.home() / ".auren"
HIVE_DB = AUREN_DIR / "hive_nodes.db"

HEAVY_TASK_TYPES = {"code_generation", "deep_rag", "32b_reasoning", "repo_audit"}
ACTUATION_TASK_TYPES = {"motor_gesture", "locomotion", "physical_chore"}

class DistributedHiveOrchestrator:
    """
    M35 Multi-Agent Collective Swarm (Distributed Hive State):
    Coordinates macOS workstation (heavy compute), Android Termux (mobile sensors/voice),
    and Humanoid Body (physical actuation) simultaneously over Tailscale/LAN.
    """

    def __init__(self, db_path: Path = HIVE_DB, stale_after_sec: float = 120.0):
        self.db_path = db_path
        self.stale_after_sec = stale_after_sec
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS hive_nodes (
                    node_id TEXT PRIMARY KEY,
                    role TEXT NOT NULL,
                    endpoint TEXT NOT NULL,
                    capabilities_json TEXT NOT NULL,
                    max_param_b REAL NOT NULL DEFAULT 1.0,
                    last_seen REAL NOT NULL
                )
            """)

    def register_node(
        self,
        node_id: str,
        role: str,
        endpoint: str,
        capabilities: List[str],
        max_param_b: float = 1.0,
        now: Optional[float] = None,
    ) -> Dict[str, Any]:
        ts = now if now is not None else time.time()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO hive_nodes (node_id, role, endpoint, capabilities_json, max_param_b, last_seen)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(node_id) DO UPDATE SET
                    role=excluded.role,
                    endpoint=excluded.endpoint,
                    capabilities_json=excluded.capabilities_json,
                    max_param_b=excluded.max_param_b,
                    last_seen=excluded.last_seen
            """, (node_id, role, endpoint, json.dumps(capabilities), float(max_param_b), ts))
        return {"status": "registered", "node_id": node_id, "role": role, "last_seen": ts}

    def list_active_nodes(self, now: Optional[float] = None) -> List[Dict[str, Any]]:
        ts = now if now is not None else time.time()
        cutoff = ts - self.stale_after_sec
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT node_id, role, endpoint, capabilities_json, max_param_b, last_seen FROM hive_nodes WHERE last_seen >= ?",
                (cutoff,),
            ).fetchall()
        return [
            {
                "node_id": r[0],
                "role": r[1],
                "endpoint": r[2],
                "capabilities": json.loads(r[3]),
                "max_param_b": r[4],
                "last_seen": r[5],
            }
            for r in rows
        ]

    def route_task(self, task_type: str, fallback_endpoint: str = "https://127.0.0.1:8443", now: Optional[float] = None) -> Dict[str, Any]:
        nodes = self.list_active_nodes(now=now)

        # 1. Heavy compute tasks offload to macOS workstation if online
        if task_type in HEAVY_TASK_TYPES:
            heavy_nodes = sorted(
                [n for n in nodes if "heavy_compute" in n["capabilities"] or n["max_param_b"] >= 14.0],
                key=lambda x: x["max_param_b"],
                reverse=True,
            )
            if heavy_nodes:
                chosen = heavy_nodes[0]
                return {
                    "target_node": chosen["node_id"],
                    "role": chosen["role"],
                    "endpoint": chosen["endpoint"],
                    "offloaded": True,
                    "safety_gate": "remote_read_only_synthesis",
                }

        # 2. Physical actuation routes strictly to humanoid node with local safety gate
        if task_type in ACTUATION_TASK_TYPES:
            bot_nodes = [n for n in nodes if n["role"] == "humanoid_body"]
            if bot_nodes:
                chosen = bot_nodes[0]
                return {
                    "target_node": chosen["node_id"],
                    "role": chosen["role"],
                    "endpoint": chosen["endpoint"],
                    "offloaded": True,
                    "safety_gate": "local_proposal_gate_and_watchdog_required",
                }

        # 3. Default: execute locally on edge node (voice/HUD/sensor triage)
        return {
            "target_node": "local_edge",
            "role": "edge_local",
            "endpoint": fallback_endpoint,
            "offloaded": False,
            "safety_gate": "local_edge_guard",
        }
