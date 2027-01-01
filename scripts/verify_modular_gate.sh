#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "[1/2] Bytecode compiling modular runtime..."
python3 -m py_compile \
    auren_core.py \
    auren_consciousness.py \
    auren_dag.py \
    auren_mcp.py \
    consciousness.py

echo "[2/2] Running SQLite persistence & DAG smoke test..."
python3 - <<'PY'
import asyncio
import os
from consciousness import PersistentConsciousness
from auren_core import AurenAgent, MindState
from auren_dag import AurenDAGOrchestrator
from auren_mcp import AurenMCPBridge

async def mock_call(sys_p: str, usr_p: str) -> str:
    return f"OK: {usr_p[:40]}"

async def main() -> None:
    db = "test_gate_auren.db"
    if os.path.exists(db):
        os.remove(db)
    try:
        c = PersistentConsciousness(db_path=db, tick_interval=0.1)
        agent = AurenAgent(mind=MindState())
        orch = AurenDAGOrchestrator(agent=agent, async_llm_call=mock_call)
        bridge = AurenMCPBridge(orchestrator=orch)

        c.start()
        c.perceive_event("user_praise", "gate check")
        dag = await orch.build_dag("verify modular pipeline")
        res = await orch.execute_dag(dag)
        assert res.startswith("OK:"), f"Unexpected output: {res}"
        await bridge.close()
        c.stop()
    finally:
        if os.path.exists(db):
            os.remove(db)

asyncio.run(main())
print("[PASS] All modular compile, SQLite, DAG, and MCP bridge checks succeeded.")
PY
