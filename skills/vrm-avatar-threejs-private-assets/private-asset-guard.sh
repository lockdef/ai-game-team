#!/bin/bash
# Fails if any licence-restricted asset is tracked or staged. Run before EVERY commit/push in a repo that serves private assets.
# usage: private-asset-guard.sh <repo> [pattern]   default pattern matches VRM/VRMA/FBX and the private-assets dir
set -uo pipefail
R=${1:-.}; P=${2:-'\.(vrm|vrma|fbx)$|private-assets/'}; cd "$R" || exit 2
fail=0
git check-ignore -q private-assets/ || { echo "private-assets/ is NOT gitignored"; fail=1; }
T=$(git ls-files | rg -i "$P" || true); [ -n "$T" ] && { echo "TRACKED:"; echo "$T"; fail=1; }
S=$(git diff --cached --name-only | rg -i "$P" || true); [ -n "$S" ] && { echo "STAGED:"; echo "$S"; fail=1; }
U=$(git status --porcelain --untracked-files=all | rg -i "$P" || true); [ -n "$U" ] && { echo "UNTRACKED (would be added by git add -A):"; echo "$U"; fail=1; }
[ $fail = 0 ] && echo "private asset guard: clean" ; exit $fail
