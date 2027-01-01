#!/usr/bin/env bash
set -e
HOOK_PATH="$(git rev-parse --git-dir)/hooks/pre-commit"
cat << 'HOOK' > "$HOOK_PATH"
#!/usr/bin/env bash
echo "[AUREN PRE-COMMIT] Scanning staged files for Google Sign-In vulnerabilities..."
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM)
if [ -z "$STAGED_FILES" ]; then
    exit 0
fi

TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT
for f in $STAGED_FILES; do
    mkdir -p "$TMP_DIR/$(dirname "$f")"
    git show ":$f" > "$TMP_DIR/$f"
done

OUTPUT=$(python3 ~/auren-code-agent/agent.py "$TMP_DIR" 2>&1)
if echo "$OUTPUT" | grep -q "\[AUREN ALERT\]"; then
    echo "$OUTPUT"
    echo "[AUREN BLOCKED] Commit rejected due to Google Sign-In security flaws."
    echo "Run 'auren-agent . --fix' to auto-heal, then stage and commit again."
    exit 1
fi
echo "[AUREN PRE-COMMIT] Passed clean."
HOOK
chmod +x "$HOOK_PATH"
echo "[+] Installed Auren pre-commit hook at $HOOK_PATH"
