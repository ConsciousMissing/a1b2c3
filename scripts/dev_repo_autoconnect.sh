#!/usr/bin/env bash
set -euo pipefail

DEV_USER="${DEV_USER:-ConsciousMissing}"
DEV_EMAIL="${DEV_EMAIL:-consciousmissin@gmail.com}"
VISIBILITY="${1:-public}"

git config --global user.name "$DEV_USER"
git config --global user.email "$DEV_EMAIL"
git config --global init.defaultBranch main
git config --global credential.helper store

REPO_NAME="$(basename "$(pwd)")"
[ ! -d ".git" ] && git init -b main

if [ ! -f ".gitignore" ]; then
    printf "__pycache__/\n*.py[cod]\n.venv/\n.env\n*.db\n*.log\n.DS_Store\n" > .gitignore
fi
if [ ! -f "README.md" ]; then
    printf "# %s\n\nCreated by **%s** via Auren Dev Auto-Connect.\n" "$REPO_NAME" "$DEV_USER" > README.md
fi
if ! git rev-parse --verify HEAD >/dev/null 2>&1; then
    git add .gitignore README.md && git commit -m "chore: initial scaffold"
fi

if ! git remote get-url origin >/dev/null 2>&1; then
    TOKEN="$(grep -o 'https://[^:]*:[^@]*@github.com' ~/.git-credentials | head -n1 | cut -d: -f3 | cut -d@ -f1)"
    PRIVATE_BOOL="false"
    [ "$VISIBILITY" = "--private" ] || [ "$VISIBILITY" = "private" ] && PRIVATE_BOOL="true"
    curl -sS -X POST "https://github.com" \
      -H "Authorization: token $TOKEN" \
      -H "Accept: application/vnd.github+json" \
      -d "{\"name\":\"$REPO_NAME\",\"private\":$PRIVATE_BOOL}" >/dev/null
    git remote add origin "https://github.com"
fi

BRANCH="$(git rev-parse --abbrev-ref HEAD)"
git push -u origin "$BRANCH"
echo "[OK] $DEV_USER/$REPO_NAME ($BRANCH) synced to GitHub."
