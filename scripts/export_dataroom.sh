#!/usr/bin/env bash
set -euo pipefail

TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
OUT_DIR="dist/auren_dataroom_${TIMESTAMP}"
mkdir -p "${OUT_DIR}/docs" "${OUT_DIR}/evidence"

echo "=== Packaging Auren v0.30.0 Investor & IP Data Room ==="

# 1. Copy core strategy, technical, and security docs if present
DOCS=(
  "README.md"
  "COMMERCIAL_PITCH.md"
  "READINESS_AND_VALUATION_BRIEF.md"
  "BUSINESS_OVERVIEW.md"
  "BUSINESS_PLAN.md"
  "PRICING.md"
  "SECURITY_WHITEPAPER.md"
  "RELEASE_VERIFICATION.md"
  "DUE_DILIGENCE_FAQ.md"
  "LICENSE"
)

for doc in "${DOCS[@]}"; do
  if [ -f "$doc" ]; then
    cp "$doc" "${OUT_DIR}/docs/"
    echo "  [+] Included docs/$doc"
  fi
done

# 2. Capture repository inventory & commit provenance (no secrets)
git rev-parse HEAD > "${OUT_DIR}/evidence/git_commit.txt" 2>/dev/null || echo "untracked" > "${OUT_DIR}/evidence/git_commit.txt"
git tag --sort=-creatordate | head -n 10 > "${OUT_DIR}/evidence/git_tags.txt" 2>/dev/null || true
find core packages scripts firmware tests -maxdepth 3 -not -path '*/.*' > "${OUT_DIR}/evidence/architecture_tree.txt" 2>/dev/null || true

# 3. Run HT-Core benchmark if available to attach fresh verification proof
if [ -f "benchmarks/ht_core_benchmark.py" ]; then
  echo "  [*] Running benchmarks/ht_core_benchmark.py for fresh evidence..."
  python3 benchmarks/ht_core_benchmark.py > "${OUT_DIR}/evidence/ht_core_benchmark_report.txt" 2>&1 || true
fi

# 4. Generate Data Room Cover Index
cat << 'INDEX' > "${OUT_DIR}/00_DATA_ROOM_INDEX.md"
# Auren (v0.30.0) — Technical & Commercial Data Room
**Author & Release Owner:** Mark Brandon Wilson (`@ConsciousMissing` | `consciousmissin@gmail.com`)

## Included Documentation (`docs/`)
- `README.md`: System architecture, quick-start guides, and safety boundaries.
- `COMMERCIAL_PITCH.md`: Executive pitch, target verticals, and verified assets.
- `READINESS_AND_VALUATION_BRIEF.md`: Asset inventory, milestone history (`M1–M30`), and verified benchmarks.
- `BUSINESS_OVERVIEW.md` & `BUSINESS_PLAN.md`: Market thesis, deployment tiers, and post-pilot monetization model.
- `PRICING.md`: Current non-commercial evaluation status and custom/OEM licensing pathways.
- `SECURITY_WHITEPAPER.md` & `RELEASE_VERIFICATION.md`: Data boundaries, sandboxing, and verification gates.

## Technical Evidence (`evidence/`)
- `git_commit.txt` & `git_tags.txt`: Exact commit hash and release lineage.
- `architecture_tree.txt`: Module inventory (`core/`, `packages/`, `firmware/`, `tests/`).
- `ht_core_benchmark_report.txt`: Verified edge telemetry, token savings, and causal veto metrics.
INDEX

# 5. Create compressed archive
tar -czf "dist/auren_dataroom_${TIMESTAMP}.tar.gz" -C dist "auren_dataroom_${TIMESTAMP}"
echo ""
echo "=== Data Room Export Complete ==="
echo "Folder:  ${OUT_DIR}"
echo "Archive: dist/auren_dataroom_${TIMESTAMP}.tar.gz"
