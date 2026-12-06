#!/usr/bin/env bash
cd /workspace/ai-games-lab/games/009-buriki-haitatsu
for i in 1 2 3; do bash check.sh > /tmp/009-check$i.log 2>&1; rc=$?; echo "run$i rc=$rc"; [ $rc != 0 ] && cp -r $(ls -d qa/evidence/run-* | tail -1) /workspace/ai-games-lab-build/009-video/failed-evidence-$i; done
echo CHECK3_DONE
