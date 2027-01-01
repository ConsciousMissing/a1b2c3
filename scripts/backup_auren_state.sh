#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

STAMP="$(date +%Y%m%d_%H%M%S)"
DEST="backups/auren_backup_${STAMP}"
mkdir -p "$DEST"

if [ -f "auren_mind.db" ]; then
    cp "auren_mind.db" "$DEST/"
    echo "[Backup] Saved auren_mind.db -> $DEST/"
fi

if [ -d "$HOME/.auren" ]; then
    cp -r "$HOME/.auren" "$DEST/dot_auren"
    echo "[Backup] Saved ~/.auren -> $DEST/dot_auren"
fi

echo "[Done] Snapshot complete at $DEST"
