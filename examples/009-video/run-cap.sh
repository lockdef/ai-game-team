#!/bin/bash
V=/workspace/ai-games-lab-build/009-video; cd $V; rm -rf cap
/home/box/agent-data/workflows/deterministic-gameplay-video/parallel-capture.sh $V/cap /workspace/ai-games-lab games/009-buriki-haitatsu/index.html "record=30&bot=1&q=high" 4 3 5 > cap.log 2>&1
echo "CAPTURE_DONE rc=$?" >> $V/r4.log
