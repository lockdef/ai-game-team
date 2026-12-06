#!/bin/bash
# ~60 s highlight: [0,A) + [D-B, D) with a short dip at the join; same H.264/AAC settings as encode.sh
set -euo pipefail
IN=$1; OUT=$2; A=${3:-47}; B=${4:-12}
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN"); S=$(python3 -c "print($D-$B)")
ffmpeg -y -loglevel error -i "$IN" -filter_complex \
 "[0:v]trim=0:$A,setpts=PTS-STARTPTS,fade=t=out:st=$(python3 -c "print($A-0.25)"):d=0.25[v0];[0:v]trim=$S:$D,setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.25[v1];\
  [0:a]atrim=0:$A,asetpts=PTS-STARTPTS,afade=t=out:st=$(python3 -c "print($A-0.3)"):d=0.3[a0];[0:a]atrim=$S:$D,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.3[a1];\
  [v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
 -c:v libx264 -preset slow -crf 20 -maxrate 3000k -bufsize 6000k -pix_fmt yuv420p -profile:v high -level 4.1 -g 60 \
 -c:a aac -b:a 160k -ar 44100 -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of compact "$OUT"
D2=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")
ffmpeg -y -loglevel error -ss 14 -i "$OUT" -frames:v 1 "${OUT%.mp4}-poster.png"
ffmpeg -y -loglevel error -i "$OUT" -vf "fps=16/$D2,scale=320:-1,tile=4x4" -frames:v 1 "${OUT%.mp4}-sheet.jpg"
