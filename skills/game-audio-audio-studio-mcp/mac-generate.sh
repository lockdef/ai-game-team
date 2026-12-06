#!/bin/bash
# ONE approval-gated call on the GPU Mac: (first time) install, then run every job, then pack the takes.
# usage (on the Mac):  bash mac-generate.sh <workdir> <jobs.json> <tag>
# Keeps uv, ffmpeg, model weights and outputs inside <workdir>/asm so nothing else on the Mac is touched.
set -euo pipefail
W=$1; JOBS=$2; TAG=$3
mkdir -p "$W/asm" && cd "$W/asm"
export AUDIO_STUDIO_HOME=$PWD AUDIO_STUDIO_OUTPUT_DIR=$PWD/out/$TAG HF_HOME=$PWD/hf UV_CACHE_DIR=$PWD/uv-cache
export PATH="$PWD/bin:$HOME/.local/bin:$PATH"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
[ -f .setup-done ] || { uvx --python 3.11 audio-studio-mcp setup -y && touch .setup-done; }   # ~6-7 GB weights, anonymous download
cp "$JOBS" "jobs-$TAG.json"
uv run --python 3.11 --with mcp python mcpcall.py "jobs-$TAG.json" "results-$TAG.json"
# macOS tar adds ._AppleDouble files + xattr headers that break/clutter extraction on Linux
COPYFILE_DISABLE=1 tar --no-xattrs -czf "take-$TAG.tgz" -C out "$TAG"
ls -la "take-$TAG.tgz"; echo GENERATE_DONE
