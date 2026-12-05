#!/bin/bash
# Copy the team into the standalone repo folder (no videos, frames, packs, audio, screenshots).
set -e; SRC=$(cd "$(dirname "$0")" && pwd); DST=${1:-/workspace/ai-game-team}
mkdir -p "$DST"; find "$DST" -mindepth 1 -maxdepth 1 ! -name .git ! -name README.md -exec rm -rf {} +
tar -C "$SRC" -cf - --exclude=video-cache --exclude='*.mp4' --exclude='*.jpg' --exclude='*.png' --exclude='*.tgz' --exclude='*.wav' --exclude='*.ogg' --exclude='*.m4a' --exclude=frames --exclude=__pycache__ --exclude='runs/baseline-008/dry' --exclude='*.out' . | tar -C "$DST" -xf -
mkdir -p "$DST/parts"; for f in part1.md part2.md part3.md part4.md part5.md; do [ -f "$DST/$f" ] && mv -f "$DST/$f" "$DST/parts/$f"; done; true
