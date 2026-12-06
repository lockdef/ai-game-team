#!/bin/bash
# Encode JPEG frames + mixed WAV into an iPhone/LINE/Slack-friendly H.264 MP4 and a poster.
# usage: encode.sh <frames_dir> <mix.wav> <fps> <out.mp4>
set -euo pipefail
F=$1; A=$2; FPS=$3; OUT=$4
ffmpeg -y -loglevel error -framerate "$FPS" -i "$F/f%05d.jpg" -i "$A" \
  -vf "scale=in_range=full:out_range=tv,format=yuv420p" -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:v libx264 -preset slow -crf 20 -maxrate 3000k -bufsize 6000k -pix_fmt yuv420p -profile:v high -level 4.1 -g $((FPS*2)) \
  -c:a aac -b:a 160k -ar 44100 -movflags +faststart -shortest "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels:format=duration,size -of compact "$OUT"
# poster from ~1/3 in; contact sheet of 12 evenly spaced frames for a visual check
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")
ffmpeg -y -loglevel error -ss "$(python3 -c "print($D/3)")" -i "$OUT" -frames:v 1 "${OUT%.mp4}-poster.png"
ffmpeg -y -loglevel error -i "$OUT" -vf "fps=12/$D,scale=320:-1,tile=4x3" -frames:v 1 "${OUT%.mp4}-sheet.jpg"
