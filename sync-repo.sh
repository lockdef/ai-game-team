#!/bin/bash
# Copy the team into the standalone repo folder (no videos, frames, packs, audio, screenshots).
set -e; SRC=$(cd "$(dirname "$0")" && pwd); DST=${1:-/workspace/ai-game-team}
mkdir -p "$DST"; find "$DST" -mindepth 1 -maxdepth 1 ! -name .git ! -name README.md -exec rm -rf {} +
tar -C "$SRC" -cf - --exclude=video-cache --exclude='*.mp4' --exclude='*.jpg' --exclude='*.png' --exclude='*.tgz' --exclude='*.wav' --exclude='*.ogg' --exclude='*.m4a' --exclude=frames --exclude=__pycache__ --exclude='runs/baseline-008/dry' --exclude='*.out' . | tar -C "$DST" -xf -
mkdir -p "$DST/parts"; for f in part1.md part2.md part3.md part4.md part5.md; do [ -f "$DST/$f" ] && mv -f "$DST/$f" "$DST/parts/$f"; done; true
# Name guard (owner rule 2026-12-06): fail if the owner real name or a macOS home-dir path is in the repo.
# Patterns live OUTSIDE the repo so the guard itself does not contain the name.
GUARD=${NAME_GUARD:-/home/box/agent-data/name-guard.txt}
if [ -f "$GUARD" ] && rg -n -i -F -f "$GUARD" "$DST" --glob '!.git' >/dev/null 2>&1; then
  echo "NAME GUARD: owner name or macOS home path found - refusing:"; rg -l -i -F -f "$GUARD" "$DST" --glob '!.git'; exit 9
fi
