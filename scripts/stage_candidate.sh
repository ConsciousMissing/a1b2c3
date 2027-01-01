#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "[1/3] Running modular verification gate..."
./scripts/verify_modular_gate.sh

echo "[2/3] Creating pre-commit state backup..."
./scripts/backup_auren_state.sh

echo "[3/3] Staging updated runtime, docs, and helper scripts..."
git add \
    auren_core.py \
    auren_consciousness.py \
    auren_dag.py \
    auren_mcp.py \
    consciousness.py \
    PRESS_RELEASE.md \
    READINESS_AND_VALUATION_BRIEF.md \
    PRICING.md \
    scripts/run_auren_termux.sh \
    scripts/verify_modular_gate.sh \
    scripts/backup_auren_state.sh \
    scripts/update_docs_contact.sh \
    scripts/stage_candidate.sh

git --no-pager status -s
echo "[Ready] Files staged. Review with 'git --no-pager diff --cached' before committing."
