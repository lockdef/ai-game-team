#!/bin/bash
# r5 pipeline (resumable by marker): check x3 -> capture -> mixdown -> encode full -> ~60 s cut
G=/workspace/ai-games-lab/games/009-buriki-haitatsu; V=/workspace/ai-games-lab-build/009-video; L=$V/r5.log
m() { grep -q "^$1" $L 2>/dev/null; }
if ! m CHECKS_DONE; then cd $G; rm -f /tmp/009-chk.sum; for i in 1 2 3; do ./check.sh > /tmp/009-chk$i.log 2>&1; echo "run$i rc=$?" >> /tmp/009-chk.sum; done; echo "CHECKS_DONE $(date +%H:%M) $(tr '\n' ' ' < /tmp/009-chk.sum)" >> $L; fi
cd $V
if ! m CAPTURE_DONE; then rm -rf cap; /home/box/agent-data/workflows/deterministic-gameplay-video/parallel-capture.sh $V/cap /workspace/ai-games-lab games/009-buriki-haitatsu/index.html "record=30&bot=1&q=high" 4 3 5 > cap.log 2>&1; echo "CAPTURE_DONE $(date +%H:%M) rc=$?" >> $L; fi
if ! m MIX_DONE; then ./venv/bin/python mixdown-009.py cap/audio-log.json mix.wav > mix.log 2>&1; echo "MIX_DONE $(date +%H:%M) rc=$? $(tail -1 mix.log)" >> $L; fi
if ! m ENCODE_DONE; then ./encode-local.sh cap/frames mix.wav 30 009-full.mp4 > enc.log 2>&1; echo "ENCODE_DONE $(date +%H:%M) rc=$?" >> $L; fi
if ! m CUT_DONE; then ./cut.sh 009-full.mp4 buriki-haitatsu-play.mp4 47 12 > cut.log 2>&1; echo "CUT_DONE $(date +%H:%M) rc=$? $(tail -1 cut.log)" >> $L; fi
