#!/bin/bash
# Commit ONLY the paths you own in a shared repo, after the private-asset guard, then push and print what to verify.
# usage: publish.sh <repo> "<commit message>" <path> [path ...]     e.g. games/008-x knowledge/visual/x.md README.md index.html
set -euo pipefail
R=$1; MSG=$2; shift 2; cd "$R"
git pull --rebase --autostash origin main            # another agent (reports/articles) pushes to the same repo
# private-asset guard (same checks as vrm-avatar-threejs-private-assets/private-asset-guard.sh)
git check-ignore -q private-assets/ || { echo "private-assets/ is NOT gitignored"; exit 1; }
git ls-files | rg -i '\.(vrm|vrma|fbx)$|private-assets/' && { echo "restricted file tracked"; exit 1; }
git add -- "$@"                                       # never `git add -A`: leaves other agents' / unrelated changes alone
git diff --cached --stat
git diff --cached --name-only | rg -i '\.(vrm|vrma|fbx)$|private-assets/' && { echo "restricted file staged"; exit 1; }
git commit -m "$MSG"
git push origin HEAD:main
git log --oneline -1
