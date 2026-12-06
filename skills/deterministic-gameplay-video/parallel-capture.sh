#!/bin/bash
# Dry run (audio log + frame count), then N parallel capture segments into one frames/ folder.
# usage: parallel-capture.sh <workdir> <siteRoot> <gamePath> "<query>" [N=4] [titleSec=3] [tailSec=5]
# Each segment replays the sim from frame 0 without rendering until its range (deterministic), so segments join exactly.
set -euo pipefail
W=$1; ROOT=$2; GP=$3; Q=$4; N=${5:-4}; TS=${6:-3}; TL=${7:-5}; HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$W/dry" "$W/frames"
node "$HERE/record.mjs" "$W/dry" "$ROOT" "$GP" "$Q" 99999 "$TS" "$TL" 0 999999 1 | tee "$W/dry.log"
TOTAL=$(node -e "console.log(require('$W/dry/audio-log.json').frames)"); SEG=$(( (TOTAL + N - 1) / N )); echo "total $TOTAL frames, $N x $SEG"
for i in $(seq 0 $((N-1))); do
  node "$HERE/record.mjs" "$W/frames" "$ROOT" "$GP" "$Q" 99999 "$TS" "$TL" $((i*SEG)) $(((i+1)*SEG)) 0 > "$W/seg$i.log" 2>&1 &
done
wait; GOT=$(ls "$W/frames"/f*.jpg | wc -l); echo "captured $GOT / $TOTAL"; [ "$GOT" -eq "$TOTAL" ] || { echo "MISSING FRAMES"; exit 1; }
cp "$W/dry/audio-log.json" "$W/audio-log.json"
