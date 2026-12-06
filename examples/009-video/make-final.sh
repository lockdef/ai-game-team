#!/bin/bash
# copy latest qa evidence shots to final/ and build before/after (r0 left, final right)
set -e
G=/workspace/ai-games-lab/games/009-buriki-haitatsu; D=/workspace/ai-games-lab-build/009-deliver
E=$(ls -d $G/qa/evidence/run-* | tail -1); rm -rf $D/final; mkdir -p $D/final; cp $E/*.jpg $D/final/
cp $D/final/desktop-play.jpg $D/009-desktop-play.jpg; cp $D/final/mobile-play.jpg $D/009-mobile-play.jpg; cp $D/final/desktop-title.jpg $D/009-desktop-title.jpg
python3 - <<'PY'
from PIL import Image, ImageDraw
B='/workspace/ai-games-lab-build/009-look/r0/pack/after/'; F='/workspace/ai-games-lab-build/009-deliver/final/'
rows=['desktop-play','desktop-closeup','desktop-fall','desktop-title']
W=960; H=540; pad=8; lab=26
im=Image.new('RGB',(W*2+pad*3,(H+lab)*len(rows)+pad*(len(rows)+1)),(30,32,40)); d=ImageDraw.Draw(im)
for i,r in enumerate(rows):
    y=pad+i*(H+lab+pad)
    for j,(src,t) in enumerate(((B,'r0 before'),(F,'final after'))):
        x=pad+j*(W+pad); a=Image.open(src+r+'.jpg').convert('RGB').resize((W,H)); im.paste(a,(x,y+lab)); d.text((x+4,y+6),f'{t}: {r}',fill=(235,230,215))
im.save('/workspace/ai-games-lab-build/009-deliver/009-before-after.jpg',quality=86); print(im.size)
PY
echo "final from $E"
