#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

PY_BIN="${VIRTUAL_ENV:+$VIRTUAL_ENV/bin/python}"
[ -z "$PY_BIN" ] && [ -x ".venv/bin/python" ] && PY_BIN=".venv/bin/python"
[ -z "$PY_BIN" ] && PY_BIN="$(command -v python3 || command -v python)"

[ -f scripts/code_healer.py ] && "$PY_BIN" scripts/code_healer.py --fix
[ -f scripts/bug_shield.py ] && "$PY_BIN" scripts/bug_shield.py
"$PY_BIN" -m unittest -v tests/test_rag_dag_discovery.py

"$PY_BIN" - <<'PYEOF'
try:
    from core.m28_bridge import ingest_path_to_rag, run_discovery_query
    n = ingest_path_to_rag("README.md") + ingest_path_to_rag("core")
    print(f"[M28 RAG] Indexed {n} chunks")
    res = run_discovery_query("audit UnifiedTriadCortex and M28 RAG DAG discovery bridge")
    print(f"[M28 Discovery] {len(res['discoveries'])} event(s)")
except Exception as e:
    print(f"[M28 Offline] {e}")
PYEOF

find . -type d \( -name "__pycache__" -o -name ".pytest_cache" \) -exec rm -rf {} + 2>/dev/null || true
find . -type f \( -name "*.pyc" -o -name "*.pyo" -o -name "*.orig" -o -name "*.swp" \) -delete 2>/dev/null || true
exec ./start_pocket_hud.sh
