#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [ -f "PRICING.md" ] && ! grep -q "consciousmissin@gmail.com" PRICING.md; then
    cat <<'DOC' >> PRICING.md

## Commercial Pilot & Licensing Inquiries
* **Maintainer / Release Owner:** Mark Brandon Wilson (`@ConsciousMissing`)
* **Direct Contact:** `consciousmissin@gmail.com`
* **Status:** Developer preview — contact directly for workstation pilot access or custom commercial licensing terms.
DOC
    echo "[Docs] Appended contact details to PRICING.md"
else
    echo "[Docs] PRICING.md already up to date (or missing)."
fi
