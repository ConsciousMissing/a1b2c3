#!/usr/bin/env bash
set -euo pipefail

echo "============================================================"
echo "  AUREN v0.30.0 — Live Edge AI & Security Architecture Demo"
echo "============================================================"
sleep 1

echo -e "\n[1/3] Running Allostatic Hardware & Causal Veto Benchmarks..."
python3 benchmarks/ht_core_benchmark.py
sleep 2

echo -e "\n[2/3] Verifying Standalone Packages & Core Regression Suite..."
python3 -m unittest tests/test_ht_core.py -v
sleep 2

echo -e "\n[3/3] Repository Provenance & Pre-Commit Guard Status:"
git log -n 1 --oneline
echo "Demo complete — ready for Data Room export."
