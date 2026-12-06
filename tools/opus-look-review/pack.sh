#!/bin/bash
# usage: pack.sh <round> [video-sheet.jpg]   -> r<N>/pack.tgz from latest qa evidence
set -euo pipefail
N=$1; VS=${2:-}; H=/workspace/ai-games-lab-build/009-look; G=/workspace/ai-games-lab/games/009-buriki-haitatsu; WF=/home/box/agent-data/workflows
E=$(ls -d $G/qa/evidence/run-* | tail -1); D=$H/r$N; rm -rf $D/pack; mkdir -p $D/pack/after
cp $E/*.jpg $D/pack/after/; cp -r $E $D/evidence
python3 -c "import json;e=json.load(open('$E/evidence.json'));print(json.dumps({k:v for k,v in e.items() if 'perf' in k.lower()} or e.get('perf',{}),indent=1))" > $D/pack/perf.json || true
[ "$N" != 0 ] && cp -r $H/r0/pack/after $D/pack/before
python3 $WF/de-ai-slop-look-review/contact_sheet.py $D/pack/contact-desktop.jpg 3 $D/pack/after/desktop-*.jpg >/dev/null
python3 $WF/de-ai-slop-look-review/contact_sheet.py $D/pack/contact-mobile.jpg 4 $D/pack/after/mobile-*.jpg >/dev/null
cp /workspace/ai-games-lab-build/009/refs/refs-sheet.jpg $G/main.js $G/litho.js $G/style.css $G/index.html /workspace/ai-games-lab/knowledge/visual/showa-tin-toy-litho.md $D/pack/
sed -n "/^## 桜井政博の原則/,/^## 音/p" $G/README.md > $D/pack/sakurai-applied.md; cp $G/game-core.js $D/pack/
[ -f $G/blender/qa/review_hen.png ] && cp $G/blender/qa/review_hen.png $D/pack/
cp /workspace/ai-games-lab/knowledge/design/offscreen-objective-markers.md $D/pack/
[ -n "$VS" ] && cp $VS $D/pack/video-sheet.jpg
P=$((N-1)); [ -f $H/r$P/review.md ] && cp $H/r$P/review.md $D/pack/previous-review.md
[ -f $D/fixes.md ] && cp $D/fixes.md $D/pack/routed-fixes.md
if [ "$N" = 0 ]; then MT=$(cat $H/mode-r0.txt); MODE=BASELINE; else MT=$(cat $H/mode-review.txt); MODE=REVIEW; fi
python3 - "$H/prompt.template.md" "$D/pack/prompt.md" "$N" "$MODE" "$MT" <<'PY'
import sys; t=open(sys.argv[1]).read().replace('{ROUND}',sys.argv[3]).replace('{MODE}',sys.argv[4]).replace('{MODE_TEXT}',sys.argv[5]); open(sys.argv[2],'w').write(t)
PY
# RULE 6: every input the prompt names must be in the pack, else stop (no silent gaps)
python3 - "$D/pack" <<'PY'
import sys,re,os
d=sys.argv[1]; t=open(os.path.join(d,'prompt.md')).read()
names=set(re.findall(r'(?<![\w/])([\w.-]+\.(?:jpg|png|json|md|js|css|html))\b',t))
names-={'JSON','three.js'}
missing=sorted(n for n in names if not os.path.exists(os.path.join(d,n)) and not os.path.exists(os.path.join(d,'after',n)))
dirs=[x for x in ('after','before') if not os.path.isdir(os.path.join(d,x))]
if missing or dirs: print('PACK MISSING:',missing,dirs); sys.exit(7)
print('pack complete:',len(names),'named files present')
PY
COPYFILE_DISABLE=1 tar czf $D/pack.tgz -C $D/pack . ; ls -la $D/pack.tgz; ls $D/pack
