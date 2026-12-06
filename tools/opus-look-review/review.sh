#!/bin/bash
# COPY of the Mac script (canonical: Mac ~/ai-games-lab-work/009-look/review.sh, read 2026-12-07). Runs ON THE MAC.
# usage: review.sh <round>   expects ~/pack.tgz or ./r<N>/pack.tgz ; writes r<N>/review.md + time.txt
N=$1; D=~/ai-games-lab-work/009-look/r$N; mkdir -p $D; cd $D
[ -f ~/pack.tgz ] && mv ~/pack.tgz $D/pack.tgz
rm -rf p && mkdir p && tar xzf pack.tgz -C p && cd p
T0=$(date +%s)
caffeinate -i $HOME/.n/bin/claude -p --no-session-persistence --model opus --effort max --permission-mode default --allowedTools Read --output-format json "$(cat prompt.md)" > ../look.json 2>&1
RC=$?; T1=$(date +%s)
python3 -c "import json;d=json.load(open('../look.json'));open('../review.md','w').write(d['result'])" && echo "r$N wall $((T1-T0)) s rc=$RC" > ../time.txt
echo "REVIEW_DONE r$N rc=$RC $((T1-T0))s"
