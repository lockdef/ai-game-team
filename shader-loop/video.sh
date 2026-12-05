#!/bin/bash
# Record the deterministic play video of the current 008 build into runs/shader-008/video-r<N>/play.mp4 (same recipe as orchestrator sound_video).
N=$1; T=/workspace/ai-games-lab-build/team; V=$T/runs/shader-008/video-r$N; mkdir -p $V
node $T/tools/record.mjs $V/frames /workspace/ai-games-lab games/008-aizuri-angler/index.html "record=30&seed=16&bot=1" 99999 3 5 0 999999 0 > $V/record.log 2>&1
cp $V/frames/seams.json $V/ 2>/dev/null
uv run -q --no-project --with numpy --with soundfile --with pyloudnorm --with scipy python /workspace/ai-games-lab-build/008-mixdown.py $V/frames/audio-log.json $V/mix.wav >> $V/record.log 2>&1
ffmpeg -y -loglevel error -framerate 30 -i $V/frames/f%05d.jpg -i $V/mix.wav -vf scale=in_range=full:out_range=tv,format=yuv420p -c:v libx264 -preset medium -crf 20 -maxrate 3000k -bufsize 6000k -g 60 -c:a aac -b:a 160k -ar 44100 -shortest -movflags +faststart $V/play.mp4
ffmpeg -y -loglevel error -ss 20 -i $V/play.mp4 -frames:v 1 $V/poster.jpg
echo "- $(date +%H:%M) shader-loop video r$N: $V/play.mp4 $(ffprobe -v error -show_entries format=duration -of csv=p=0 $V/play.mp4)s" >> $T/status.md
